"""Experimental Ubisoft client session. No tickets, credentials, or entitlement bypass.
ABI and return conventions researched from UbiSlot (MIT); see docs/ubisoft-sync.md.
Never interpret a successful SDK return as confirmation of a server upload.
"""
from __future__ import annotations
import ctypes as C
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from steam_bridge import publisher_signed, NO_WINDOW

APP_ID = 2208920
GAME_ID = 7013
PUBLISHERS = ('UBISOFT ENTERTAINMENT INC.', 'Ubisoft Entertainment', 'Ubisoft Entertainment S.A.')


def cache_account(path, roots):
    p = Path(path).resolve()
    if p.name.lower() != f'{GAME_ID}.spool' or p.parent.parent not in {Path(r).resolve() for r in roots}:
        raise ValueError('Select the detected Steam Valhalla cache, not an exported copy.')
    if not p.is_file():
        raise ValueError('Cache is missing.')
    return uuid.UUID(p.parent.name)


def runtime(roots):
    for root in roots:
        path = Path(root).resolve() / 'uplay_r164.dll'
        if path.is_file() and publisher_signed(path, PUBLISHERS):
            return path
    return None


def launcher_state():
    """Read process presence only; do not print command lines or terminate processes."""
    script = r'''$ErrorActionPreference='Stop'; $p=@(Get-CimInstance Win32_Process -Filter "Name='UbisoftGameLauncher.exe' OR Name='upc.exe' OR Name='UbisoftConnect.exe'"); if (!$p.Count) { 'closed' } elseif (@($p | Where-Object { !$_.CommandLine }).Count) { 'unknown' } elseif (@($p | Where-Object { $_.CommandLine -match '(?i)(?:^|\s)-upc_uplay_id(?:\s|=)' }).Count) { 'busy' } else { 'ready' }'''
    try:
        result = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],
                                capture_output=True,text=True, timeout=15, creationflags=NO_WINDOW)
        state = result.stdout.strip()
        if result.returncode == 0 and state in ('ready','busy','closed','unknown'):
            return state
    except (OSError, subprocess.TimeoutExpired):
        pass
    return 'unknown'


class ClientSdk:
    def __init__(self, path):
        self.dll = C.CDLL(str(path), winmode=0x1100)
        self.startup = self.dll.UPLAY_Startup
        self.startup.argtypes = [C.c_uint32]; self.startup.restype = C.c_int
        self.connected = self.dll.UPLAY_USER_IsConnected
        self.connected.argtypes = []; self.connected.restype = C.c_int
        self.account = self.dll.UPLAY_USER_GetAccountIdUtf8
        self.account.argtypes = []; self.account.restype = C.c_char_p
        self.quit = self.dll.UPLAY_Quit
        self.quit.argtypes = []; self.quit.restype = C.c_int


def cycle(sdk, expected_account, pause=time.sleep):
    result = {'startup':None,'connected':False,'account_match':False,'quit':None,'server_confirmed':False}
    started = False
    try:
        result['startup'] = sdk.startup(GAME_ID)
        started = result['startup'] in (0,2)
        if not started:
            result['error'] = 'SDK rejected startup.'
            return result
        # Allow a brief client handshake. No credential or ticket API calls.
        for _ in range(10):
            if sdk.connected():
                result['connected'] = True
                break
            pause(1)
        if not result['connected']:
            result['error'] = 'Ubisoft session did not report an online connection.'
            return result
        raw = sdk.account()
        try:
            result['account_match'] = uuid.UUID(raw.decode('ascii')) == expected_account
        except (ValueError, AttributeError, UnicodeError):
            result['account_match'] = False
        if not result['account_match']:
            result['error'] = 'Connected account did not match the selected cache.'
            return result
        pause(5)
    finally:
        if started:
            result['quit'] = sdk.quit()
    return result


def run_worker(request, response, ubi_roots, spool_roots):
    request, response = Path(request).resolve(), Path(response).resolve()
    if request.parent != response.parent or request.name != 'request.json' or response.name != 'response.json':
        raise ValueError('Invalid worker files.')
    try:
        req = json.loads(request.read_text(encoding='utf-8'))
        if req.get('confirmed') is not True or req.get('appid') != APP_ID:
            raise ValueError('Explicit Valhalla ownership/account confirmation required.')
        expected = cache_account(req['cache'], spool_roots)
        state = launcher_state()
        if state != 'ready':
            raise ValueError(f'Ubisoft Connect not available or another session may be active ({state}).')
        path = runtime(ubi_roots)
        if path is None or C.sizeof(C.c_void_p)!=8:
            raise ValueError('A verified Ubisoft x64 SDK is required.')
        result = cycle(ClientSdk(path), expected)
    except Exception as exc:
        result = {'error':str(exc),'server_confirmed':False}
    with response.open('x',encoding='utf-8') as f:
        json.dump(result,f)


def run_session(cache):
    entry = [sys.executable] if getattr(sys,'frozen',False) else [sys.executable,str(Path(__file__).with_name('ac_workbench.py').resolve())]
    with tempfile.TemporaryDirectory(prefix='acwb-ubi-') as folder:
        request = Path(folder)/'request.json'; response = Path(folder)/'response.json'
        request.write_text(json.dumps({'confirmed':True,'appid':APP_ID,'cache':str(cache)}),encoding='utf-8')
        try:
            proc = subprocess.run([*entry,'--ubi-worker',str(request),str(response)],cwd=folder,
                                  env=dict(os.environ,PYINSTALLER_RESET_ENVIRONMENT='1'),timeout=90,creationflags=NO_WINDOW,capture_output=True)
        except subprocess.TimeoutExpired:
            return {'error':'SDK worker timed out; session/sync outcome unknown. Check Ubisoft Connect before retrying.','server_confirmed':False}
        if proc.returncode or not response.exists():
            return {'error':f'SDK worker ended without a report ({proc.returncode}); outcome unknown.','server_confirmed':False}
        return json.loads(response.read_text(encoding='utf-8'))
