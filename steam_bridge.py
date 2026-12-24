"""Isolated, opt-in Steamworks session for owned Assassin's Creed games.

No passwords, tickets, cookies, DLL injection, Ubisoft impersonation, or server
permission bypass. The user's locally installed Valve-signed Steamworks runtime
is copied into a temporary worker directory; it is never redistributed.
"""
from __future__ import annotations

import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

APP_IDS = frozenset((15100,33230,48190,201870,208480,260210,242050,277590,
    289650,311560,368500,354380,359610,359600,582160,812140,911400,
    2208920,3035570,3159330,3751950))
STEAM64_BASE = 76561197960265728
MAX_SELECTED = 20
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
MAX_DLL_SIZE = 32 * 1024 * 1024


def parse_text_vdf(text: str) -> dict:
    """Parse the quoted KeyValues subset used by Steam login/library metadata."""
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|[{}]|//[^\n]*|[^\s{}"]+', text.lstrip("\ufeff"))
    tokens = [t for t in tokens if not t.startswith("//")]
    pos = 0
    def unquote(token):
        if token.startswith('"'):
            return re.sub(r'\\(["\\])', r'\1', token[1:-1])
        return token
    def obj(depth=0, nested=False):
        nonlocal pos
        if depth > 40:
            raise ValueError("VDF nesting too deep")
        result = {}
        while pos < len(tokens):
            key = tokens[pos]; pos += 1
            if key == "}":
                if not nested: raise ValueError("Unexpected VDF closing brace")
                return result
            if key == "{" or pos == len(tokens):
                raise ValueError("Invalid VDF")
            value = tokens[pos]; pos += 1
            if value == "}": raise ValueError("Missing VDF value")
            result[unquote(key)] = obj(depth+1, True) if value == "{" else unquote(value)
        if nested: raise ValueError("Unclosed VDF")
        return result
    return obj()


def read_vdf(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) > 8_000_000:
        raise ValueError("VDF too large")
    return parse_text_vdf(data.decode("utf-8-sig", "replace"))


def steam_libraries(roots) -> list[Path]:
    found = []
    for root in roots:
        root = Path(root).resolve()
        found.append(root)
        try:
            obj = read_vdf(root/"steamapps"/"libraryfolders.vdf").get("libraryfolders", {})
            for key, entry in obj.items():
                if key.isdigit():
                    value = entry.get("path") if isinstance(entry, dict) else entry
                    if value:
                        p = Path(value)
                        if p.is_absolute() and p.is_dir():
                            found.append(p.resolve())
        except (OSError, ValueError, AttributeError, TypeError):
            pass
    return list(dict.fromkeys(found))


def login_accounts(steam_root: Path) -> list[dict]:
    """Return public Steam IDs, not account names, passwords or tokens."""
    try:
        users = read_vdf(steam_root/"config"/"loginusers.vdf").get("users", {})
        out = []
        for steamid, entry in users.items():
            if (steamid.isdigit() and STEAM64_BASE < int(steamid) <= STEAM64_BASE+0xffffffff
                    and isinstance(entry, dict)):
                out.append({"steamid": int(steamid), "recent": entry.get("MostRecent") == "1"})
        return sorted(out, key=lambda row: (not row["recent"], row["steamid"]))
    except (OSError, ValueError, AttributeError, TypeError):
        return []


def active_steamid():
    """Steam's documented local active account ID is only a hint until API readback."""
    if os.name != "nt":
        return None
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam\ActiveProcess") as key:
            value = winreg.QueryValueEx(key, "ActiveUser")[0]
        if isinstance(value, int) and 0 < value <= 0xffffffff:
            return STEAM64_BASE+value
    except OSError:
        pass
    return None


def suggested_account(roots) -> tuple[int|None, str]:
    known = {x["steamid"]: x for root in roots for x in login_accounts(Path(root))}
    active = active_steamid()
    if active in known:
        return active, "active"
    recent = [i for i,v in known.items() if v["recent"]]
    if len(recent) == 1:
        return recent[0], "recent"
    if len(known) == 1:
        return next(iter(known)), "local"
    return None, "ambiguous" if known else "none"


def installed(appid, roots):
    return any((p/"steamapps"/f"appmanifest_{appid}.acf").is_file() for p in steam_libraries(roots))


def schema_permissions(schema: dict, appid: int) -> dict[str, int]:
    """Interpret an absent permission as the Steam default only in a real schema.

    Conservative: any nonzero bit/parent permission is protected; duplicate
    inconsistent definitions or invalid values become -1 (unknown/protected).
    """
    out = {}
    game = schema.get(str(appid), {})
    if not isinstance(game, dict):
        return out
    for stat in game.get("stats", {}).values():
        if not isinstance(stat, dict):
            continue
        for bit in stat.get("bits", {}).values():
            if not isinstance(bit, dict) or not isinstance(bit.get("name"), str):
                continue
            name = bit["name"]
            a, b = stat.get("permission", 0), bit.get("permission", 0)
            value = (a | b) if type(a) is int and type(b) is int and a >= 0 and b >= 0 else -1
            if name in out and out[name] != value:
                value = -1
            out[name] = value
    return out


def permission_label(permission):
    return "client" if permission == 0 else "protected" if isinstance(permission,int) and permission > 0 else "unknown"


def local_permissions(appid, roots, parse_binary) -> dict[str, int]:
    result = {}
    for root in roots:
        p = Path(root)/"appcache"/"stats"/f"UserGameStatsSchema_{appid}.bin"
        try:
            values = schema_permissions(parse_binary(p.read_bytes()), appid)
            for k,v in values.items():
                if k in result and result[k] != v:
                    result[k] = -1
                else:
                    result[k] = v
        except (OSError, ValueError, AttributeError, TypeError, struct.error):
            continue
    return result


def choose_targets(rows, selected, permissions):
    """All-or-nothing preflight; never clear an achievement or bypass permission."""
    if not 1 <= len(selected) <= MAX_SELECTED or len(set(selected)) != len(selected):
        raise ValueError("Select 1–20 distinct achievements")
    index = {r["api"]:r for r in rows}
    for name in selected:
        if name not in index:
            raise ValueError("Selected achievement is missing from the live Steam list")
        if permissions.get(name) != 0:
            raise ValueError(f"Steam achievement permission is protected or unknown: {name}")
        if index[name]["unlocked"] is not False:
            raise ValueError("Select only verified locked achievements")
    return list(selected)


def looks_like_sdk(path: Path) -> bool:
    """Cheap non-executing runtime candidate check; Authenticode is mandatory later."""
    try:
        if path.name.lower() != "steam_api64.dll" or not 0 < path.stat().st_size <= MAX_DLL_SIZE:
            return False
        b = path.read_bytes()
        if b[:2] != b"MZ" or len(b) < 64:
            return False
        pe = struct.unpack_from("<I", b, 60)[0]
        if b[pe:pe+4] != b"PE\0\0" or struct.unpack_from("<H",b,pe+4)[0] != 0x8664:
            return False
        return (any(n+b"\0" in b for n in (b"SteamAPI_SteamUserStats_v012",b"SteamAPI_SteamUserStats_v013"))
            and all(n+b"\0" in b for n in (b"SteamAPI_Init", b"SteamAPI_Shutdown",
                b"SteamAPI_ISteamUserStats_GetAchievementAndUnlockTime",
                b"SteamAPI_ManualDispatch_GetNextCallback", b"SteamAPI_ISteamApps_BIsSubscribedApp")))
    except (OSError, ValueError, struct.error):
        return False


def runtime_candidates(roots, max_dirs=4000):
    """Bounded search in Steam library common directories, not the whole disk."""
    out = []
    skipped = {"content","textures","paks","pak","assets","video","movies",".git"}
    for lib in steam_libraries(roots):
        common = lib/"steamapps"/"common"
        if not common.is_dir():
            continue
        for n, (parent, dirs, files) in enumerate(os.walk(common, followlinks=False)):
            if n >= max_dirs:
                break
            parent = Path(parent)
            dirs[:] = sorted(d for d in dirs if d.lower() not in skipped)
            if len(parent.relative_to(common).parts) >= 7:
                dirs[:] = []
            for name in files:
                if name.lower() == "steam_api64.dll":
                    p = parent/name
                    if looks_like_sdk(p):
                        out.append(p.resolve())
    def mtime(p):
        try:return p.stat().st_mtime
        except OSError:return 0
    return sorted(set(out), key=mtime, reverse=True)


def publisher_signed(path: Path, publishers: tuple[str, ...]) -> bool:
    if os.name != "nt":
        return False
    # Native Windows Authenticode verification (no PowerShell or DLL execution).
    # WTHelper APIs expose the certificate of the verified signer.
    import uuid
    class Guid(C.Structure):
        _fields_=[("Data1",C.c_uint32),("Data2",C.c_uint16),("Data3",C.c_uint16),("Data4",C.c_ubyte*8)]
    class FileInfo(C.Structure):
        _fields_=[("cbStruct",C.c_uint32),("filePath",C.c_wchar_p),("file",C.c_void_p),("subject",C.c_void_p)]
    class TrustData(C.Structure):
        _fields_=[("cbStruct",C.c_uint32),("policy",C.c_void_p),("sip",C.c_void_p),
            ("ui",C.c_uint32),("revoke",C.c_uint32),("choice",C.c_uint32),("file",C.POINTER(FileInfo)),
            ("stateAction",C.c_uint32),("state",C.c_void_p),("url",C.c_wchar_p),
            ("flags",C.c_uint32),("context",C.c_uint32),("settings",C.c_void_p)]
    class ProviderCert(C.Structure):
        _fields_=[("cbStruct",C.c_uint32),("cert",C.c_void_p)]
    try:
        wintrust=C.WinDLL("wintrust.dll",winmode=0x800)
        crypt=C.WinDLL("crypt32.dll",winmode=0x800)
        verify=wintrust.WinVerifyTrust
        verify.argtypes=[C.c_void_p,C.POINTER(Guid),C.POINTER(TrustData)]
        verify.restype=C.c_long
        action=Guid.from_buffer_copy(uuid.UUID("00aac56b-cd44-11d0-8cc2-00c04fc295ee").bytes_le)
        file=FileInfo(C.sizeof(FileInfo),str(path.resolve()),None,None)
        # WTD_UI_NONE / WTD_REVOKE_NONE / WTD_CHOICE_FILE / WTD_STATEACTION_VERIFY.
        # WTD_CACHE_ONLY_URL_RETRIEVAL keeps local runtime discovery offline.
        data=TrustData(C.sizeof(TrustData),None,None,2,0,1,C.pointer(file),1,None,None,0x1000,0,None)
        try:
            if verify(None,C.byref(action),C.byref(data))!=0:
                return False
            provider=wintrust.WTHelperProvDataFromStateData
            provider.argtypes=[C.c_void_p];provider.restype=C.c_void_p
            signer=wintrust.WTHelperGetProvSignerFromChain
            signer.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint32];signer.restype=C.c_void_p
            cert=wintrust.WTHelperGetProvCertFromChain
            cert.argtypes=[C.c_void_p,C.c_uint32];cert.restype=C.POINTER(ProviderCert)
            p=provider(data.state)
            s=signer(p,0,False,0) if p else None
            c=cert(s,0) if s else None
            if not c or not c.contents.cert:return False
            name=crypt.CertGetNameStringW
            name.argtypes=[C.c_void_p,C.c_uint32,C.c_uint32,C.c_void_p,C.c_wchar_p,C.c_uint32]
            name.restype=C.c_uint32
            n=name(c.contents.cert,4,0,None,None,0)
            if not 1<n<1024:return False
            buf=C.create_unicode_buffer(n)
            if not name(c.contents.cert,4,0,None,buf,n):return False
            return buf.value.casefold() in {name.casefold() for name in publishers}
        finally:
            data.stateAction=2
            verify(None,C.byref(action),C.byref(data))
    except (OSError, ValueError, AttributeError, C.ArgumentError):
        return False


def valve_signed(path: Path) -> bool:
    return publisher_signed(path, ("Valve Corp.", "Valve Corporation"))


def find_runtime(roots):
    for path in runtime_candidates(roots)[:30]:
        if valve_signed(path):
            return path
    return None


class CallbackMessage(C.Structure):
    _fields_ = [("user", C.c_int32), ("callback", C.c_int32),
                ("data", C.c_void_p), ("size", C.c_int32)]


class SteamSession:
    """Use documented flat Steamworks exports in a dedicated, short-lived process."""
    def __init__(self, sdk, appid, expected_id):
        self.appid, self.expected_id = appid, expected_id
        self.initialized = False
        self.dll = C.CDLL(str(sdk), winmode=0x1100)

    def fn(self, name, result, *args, required=True):
        try:
            f = getattr(self.dll,name)
        except AttributeError:
            if not required:
                return None
            raise RuntimeError("Unsupported Steamworks runtime: missing " + name)
        f.restype, f.argtypes = result, list(args)
        return f

    def interface(self, base, versions):
        for version in versions:
            f = self.fn(f"SteamAPI_{base}_v{version:03}", C.c_void_p, required=False)
            if f and (ptr := f()):
                return ptr
        raise RuntimeError("Supported Steam interface not available: "+base)

    def __enter__(self):
        try:
            self.shutdown = self.fn("SteamAPI_Shutdown", None)
            if not self.fn("SteamAPI_Init", C.c_bool)():
                raise RuntimeError("Steam rejected session initialization. Check that Steam is running, online, and the game license is active.")
            self.initialized = True
            self.user = self.interface("SteamUser", (23,22,21,20))
            self.apps = self.interface("SteamApps", (9,8))
            self.stats = self.interface("SteamUserStats", (13,12))
            self.utils = self.interface("SteamUtils", (10,9))
            p = C.c_void_p
            self.steamid = self.fn("SteamAPI_ISteamUser_GetSteamID", C.c_uint64,p)(self.user)
            if self.steamid != self.expected_id:
                raise RuntimeError("Active Steam user changed; operation stopped before any achievement write.")
            if not self.fn("SteamAPI_ISteamUser_BLoggedOn", C.c_bool,p)(self.user):
                raise RuntimeError("Steam is offline or signed out.")
            if self.fn("SteamAPI_ISteamUtils_GetAppID", C.c_uint32,p)(self.utils) != self.appid:
                raise RuntimeError("Steam session AppID mismatch.")
            if not self.fn("SteamAPI_ISteamApps_BIsSubscribedApp", C.c_bool,p,C.c_uint32)(self.apps,self.appid):
                raise RuntimeError("The active Steam account has no usable license for this game.")
            self.fn("SteamAPI_ManualDispatch_Init",None)()
            self.pipe = self.fn("SteamAPI_GetHSteamPipe",C.c_int32)()
            if not self.pipe: raise RuntimeError("Steam pipe unavailable")
            self.runframe = self.fn("SteamAPI_ManualDispatch_RunFrame",None,C.c_int32)
            self.nextmsg = self.fn("SteamAPI_ManualDispatch_GetNextCallback",C.c_bool,C.c_int32,C.POINTER(CallbackMessage))
            self.free = self.fn("SteamAPI_ManualDispatch_FreeLastCallback",None,C.c_int32)
            self.num = self.fn("SteamAPI_ISteamUserStats_GetNumAchievements",C.c_uint32,p)
            self.name = self.fn("SteamAPI_ISteamUserStats_GetAchievementName",C.c_char_p,p,C.c_uint32)
            self.attr = self.fn("SteamAPI_ISteamUserStats_GetAchievementDisplayAttribute",C.c_char_p,p,C.c_char_p,C.c_char_p)
            self.get = self.fn("SteamAPI_ISteamUserStats_GetAchievementAndUnlockTime",C.c_bool,p,C.c_char_p,C.POINTER(C.c_bool),C.POINTER(C.c_uint32))
            request = self.fn("SteamAPI_ISteamUserStats_RequestCurrentStats",C.c_bool,p,required=False)
            if request:
                if not request(self.stats): raise RuntimeError("Steam rejected the current stats request.")
                result = self.wait_result(1101, 12)
                if result != 1: raise RuntimeError(f"Steam did not return current stats (result {result}).")
            else:
                # Recent SDKs have stats initialized prior to launch; require readable data.
                deadline = time.monotonic()+10
                while self.num(self.stats) == 0 and time.monotonic() < deadline:
                    self.messages();time.sleep(.15)
            return self
        except Exception:
            self.__exit__(None,None,None)
            raise

    def __exit__(self,*_):
        if self.initialized:
            self.initialized=False
            self.shutdown()

    def messages(self):
        self.runframe(self.pipe)
        msg=CallbackMessage();out=[]
        while self.nextmsg(self.pipe,C.byref(msg)):
            try:
                if msg.data and 0 <= msg.size <= 65536:
                    out.append((msg.callback,C.string_at(msg.data,msg.size)))
            finally:
                self.free(self.pipe)
        return out

    def wait_result(self, callback, seconds):
        deadline=time.monotonic()+seconds
        while time.monotonic()<deadline:
            for kind,b in self.messages():
                if kind==callback and len(b)>=12:
                    game,result=struct.unpack_from("<Qi",b)
                    if (game & 0xffffff)==self.appid:
                        if callback==1101 and len(b)>=24 and struct.unpack_from("<Q",b,16)[0]!=self.expected_id:
                            continue
                        return result
            time.sleep(.05)
        return None

    @staticmethod
    def decode(value):
        return value.decode("utf-8","replace") if value else ""

    def read(self):
        count=self.num(self.stats)
        if not 0 <= count <= 5000: raise RuntimeError("Unexpected Steam achievement count")
        rows=[]
        for i in range(count):
            api=self.name(self.stats,i)
            if not api: raise RuntimeError("Steam returned an incomplete achievement list")
            flag=C.c_bool();stamp=C.c_uint32()
            ok=self.get(self.stats,api,C.byref(flag),C.byref(stamp))
            rows.append({"api":self.decode(api),"title":self.decode(self.attr(self.stats,api,b"name")) or self.decode(api),
                "description":self.decode(self.attr(self.stats,api,b"desc")),
                "unlocked":bool(flag.value) if ok else None,"timestamp":int(stamp.value) if ok and flag.value else None})
        return rows

    def write(self, selected):
        """Client-writable only; caller preflights permissions against local schema."""
        set_achievement=self.fn("SteamAPI_ISteamUserStats_SetAchievement",C.c_bool,C.c_void_p,C.c_char_p)
        store=self.fn("SteamAPI_ISteamUserStats_StoreStats",C.c_bool,C.c_void_p)
        # Drain previous callback results before requesting a write.
        self.messages()
        accepted=[];rejected=[]
        for name in selected:
            (accepted if set_achievement(self.stats,name.encode("utf-8")) else rejected).append(name)
        if not accepted:
            return {"accepted":[],"rejected":rejected,"store_result":None,"submitted":False}
        submitted=bool(store(self.stats))
        result=self.wait_result(1102,15) if submitted else None
        return {"accepted":accepted,"rejected":rejected,"store_result":result,"submitted":submitted}


def run_worker(request_file: Path, response_file: Path, roots, parse_binary):
    """Internal worker protocol; gate mutation on real account, app, schema, selection."""
    if (request_file.parent.resolve()!=Path.cwd().resolve() or response_file.parent.resolve()!=Path.cwd().resolve()
            or not Path.cwd().name.startswith("acwb-steam-") or request_file.name!="request.json"
            or response_file.name!="response.json" or response_file.exists()):
        raise RuntimeError("Invalid worker directory")
    result={}
    try:
        req=json.loads(request_file.read_text(encoding="utf-8"))
        appid=req["appid"];expected=req["steamid"];action=req["action"]
        if type(appid) is not int or appid not in APP_IDS or type(expected) is not int or not STEAM64_BASE<expected<=STEAM64_BASE+0xffffffff:
            raise ValueError("Invalid app or Steam account")
        if action not in ("read","apply"):
            raise ValueError("Invalid operation")
        if os.name!="nt" or C.sizeof(C.c_void_p)!=8:
            raise RuntimeError("Windows x64 is required")
        sdk=Path(req["sdk"]).resolve()
        if not looks_like_sdk(sdk) or not valve_signed(sdk):
            raise RuntimeError("A compatible Valve-signed Steamworks DLL is required.")
        # Keep the AppID context entirely in this worker's isolated directory.
        sdk_copy=Path.cwd()/"steam_api64.dll"
        if sdk_copy==sdk:
            raise ValueError("Source and temporary runtime must differ")
        with sdk.open("rb") as source,sdk_copy.open("xb") as dest:
            shutil.copyfileobj(source,dest)
        if hashlib.sha256(sdk_copy.read_bytes()).digest()!=hashlib.sha256(sdk.read_bytes()).digest() or not valve_signed(sdk_copy):
            raise RuntimeError("Runtime changed during copy or signature check failed")
        with (Path.cwd()/"steam_appid.txt").open("x",encoding="ascii") as appid_file:
            appid_file.write(str(appid))
        os.environ["SteamAppId"]=str(appid)
        os.environ["SteamGameId"]=str(appid)
        with SteamSession(sdk_copy,appid,expected) as session:
            rows=session.read()
            permissions=local_permissions(appid,roots,parse_binary)
            result={"ok":True,"appid":appid,"steamid":expected,"owned":True,"rows":rows,
                    "permissions":permissions,"write":None}
            if action=="apply":
                selected=choose_targets(rows,req.get("selected",[]),permissions)
                result["write"]=session.write(selected)
                # Readback is local client state. Server confirmation uses store callback and
                # a separate later read; never treat a local flag alone as server success.
                result["rows"]=session.read()
    except Exception as exc:
        result={"ok":False,"error":str(exc)}
    with response_file.open("x",encoding="utf-8") as dest:
        json.dump(result,dest,ensure_ascii=False)


def run_session(appid, steamid, sdk, action="read", selected=()):
    """Run the helper with a bounded timeout; no Steam password or token arguments."""
    if os.name!="nt": raise RuntimeError("Windows x64 is required")
    entry=[sys.executable] if getattr(sys,"frozen",False) else [sys.executable,str(Path(__file__).with_name("ac_workbench.py").resolve())]
    with tempfile.TemporaryDirectory(prefix="acwb-steam-") as folder:
        directory=Path(folder)
        request=directory/"request.json";response=directory/"response.json"
        request.write_text(json.dumps({"appid":appid,"steamid":steamid,"sdk":str(Path(sdk).resolve()),
            "action":action,"selected":list(selected)}),encoding="utf-8")
        try:
            proc=subprocess.run([*entry,"--steam-worker",str(request),str(response)],
                cwd=directory,env=dict(os.environ,PYINSTALLER_RESET_ENVIRONMENT="1"),timeout=90,creationflags=NO_WINDOW, capture_output=True)
        except subprocess.TimeoutExpired:
            return {"ok":False,"error":"Steam session timed out. The result of any write is unknown; refresh before retrying."}
        if proc.returncode or not response.is_file():
            return {"ok":False,"error":f"Worker exit {proc.returncode} (0x{proc.returncode & 0xffffffff:08X}), no valid response. Check Steam before retrying."}
        return json.loads(response.read_text(encoding="utf-8"))
