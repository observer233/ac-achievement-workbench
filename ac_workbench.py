"""AC Achievement Workbench — local Ubisoft achievement cache inspector/editor.

Standard-library only. No Steam credentials, injection, or system clock changes.
The two services may disagree with the locally encoded timestamps.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import struct
import sys
import subprocess
import tempfile
import threading
import urllib.request
import webbrowser
from dataclasses import dataclass

VERSION = '0.3.1'
from pathlib import Path
from i18n import L, tr, configure, game_name
import achievement_localization as localization

BASE = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
SEED = Path(getattr(sys, '_MEIPASS', BASE)) / 'achievements.json'
CATALOG_CACHE = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'AC-Achievement-Workbench' / 'catalog.json'
OUTPUT = BASE / 'exports'
PREFERENCES = BASE / 'preferences.json'
SOURCE = 'https://github.com/Haoose/UPLAY_GAME_ID'


@dataclass(frozen=True)
class Game:
    appid: int
    title: str
    steam_ids: tuple[int, ...]
    other_ids: tuple[int, ...] = ()
    no_achievements: bool = False


# Steam product IDs and Ubisoft game IDs are different namespaces. The Steam IDs
# below are game-specific candidates from the public Ubisoft ID list / guide.
# Non-Steam variants are shown for identification, never silently patched.
GAMES = (
    Game(15100, '刺客信条：导演剪辑版', (), (82,), True),
    Game(33230, '刺客信条 II', (4919,), (4,), True),
    Game(48190, '刺客信条：兄弟会', (), (26,), True),
    Game(201870, '刺客信条：启示录', (59,), (40,)),
    Game(208480, '刺客信条 III（原版）', (54,), (103, 104, 105)),
    Game(260210, '刺客信条：解放 HD', (632,), (625,)),
    Game(242050, '刺客信条 IV：黑旗', (437,), (273, 441, 442)),
    Game(277590, '刺客信条：自由呐喊', (665,), (664,)),
    Game(289650, '刺客信条：大革命', (857, 945), (720, 944)),
    Game(311560, '刺客信条：叛变', (934, 1187, 1662), (895, 1186, 1661)),
    Game(368500, '刺客信条：枭雄', (1957, 1958), (1875, 1955, 1956)),
    Game(354380, '刺客信条编年史：中国', (1841,), (1651,)),
    Game(359610, '刺客信条编年史：印度', (1849,), (1847,)),
    Game(359600, '刺客信条编年史：俄罗斯', (1850,), (1848,)),
    Game(582160, '刺客信条：起源', (4923,), (3539,)),
    Game(812140, '刺客信条：奥德赛', (5092,), (5059,)),
    Game(911400, '刺客信条 III（重制版）', (5184,), (5183,)),
    Game(2208920, '刺客信条：英灵殿', (7013,), (13504,)),
    Game(3035570, '刺客信条：幻景', (6101,), (6100,)),
    Game(3159330, '刺客信条：影', (1081,), (8006,)),
    Game(3751950, '刺客信条 IV：黑旗 重制版', (66088,), (65043,)),
)

# Public Steam API snapshots retrieved 2026-12-23. Each range was checked
# against the returned sorted identifiers, not a guessed achievement count.
# Four additional products come from the local Steam binary schema JSON.
PUBLIC_RANGES = {
    208480: ('ACreed3_Ach_', 45, (32,)),
    260210: ('ACLiberation_Ach_', 30, ()),
    277590: ('ACFreedomCry_Ach_', 12, ()),
    289650: ('ACU_Ach_', 57, ()),
    311560: ('ACRogue_Ach_', 46, ()),
    368500: ('ACSyn_Ach_', 56, ()),
    354380: ('ACCChina_Ach_', 18, ()),
    359610: ('ACCIndia_Ach_', 18, ()),
    359600: ('ACCRussia_Ach_', 17, ()),
    582160: ('', 67, ()),
    812140: ('', 93, ()),
    911400: ('AC3Remaster_Ach_', 84, ()),
    3035570: ('ACMirage_Ach_', 61, ()),
    3751950: ('ACObsidian_Ach_', 49, ()),
}


@dataclass(frozen=True)
class Record:
    id: int
    timestamp: int


def varint(n: int) -> bytes:
    if not 0 <= n <= 0xFFFFFFFFFFFFFFFF:
        raise ValueError('不支持的整数')
    b = bytearray()
    while n > 127:
        b.append((n & 127) | 128)
        n >>= 7
    b.append(n)
    return bytes(b)


def read_varint(data: bytes, pos: int, end: int) -> tuple[int, int]:
    value = 0
    for shift in range(0, 70, 7):
        if pos >= end:
            raise ValueError(L('变长整数被截断'))
        byte = data[pos]
        pos += 1
        value |= (byte & 127) << shift
        if byte < 128:
            if value > 0xFFFFFFFFFFFFFFFF:
                raise ValueError('整数溢出')
            return value, pos
    raise ValueError(L('无效变长整数'))


def field(data: bytes, pos: int, end: int, tag: int) -> int:
    if pos >= end or data[pos] != tag:
        raise ValueError(f'不支持的缓存结构：偏移 {pos}，需要 tag 0x{tag:02X}')
    return pos + 1


def encode_record(record: Record) -> bytes:
    if not 1 <= record.id <= 0xFFFFFFFF or not 0 < record.timestamp <= 0xFFFFFFFF:
        raise ValueError('成就编号与时间戳必须在受支持范围内')
    ach = b'\x08' + varint(record.id)
    inner = b'\x0a' + varint(len(ach)) + ach + b'\x10' + varint(record.timestamp)
    return b'\x0a' + varint(len(inner)) + inner


def parse_spool(data: bytes) -> list[Record]:
    """Strictly accept the observed nested protobuf achievement record format."""
    if len(data) > 2_000_000:
        raise ValueError(L('缓存超过大小限制'))
    records = []
    pos = 0
    while pos < len(data):
        start = pos
        pos = field(data, pos, len(data), 0x0A)
        size, pos = read_varint(data, pos, len(data))
        end = pos + size
        if end > len(data):
            raise ValueError(L('记录长度超出文件边界'))
        pos = field(data, pos, end, 0x0A)
        size, pos = read_varint(data, pos, end)
        inner_end = pos + size
        if inner_end > end:
            raise ValueError(L('编号长度超出记录边界'))
        pos = field(data, pos, inner_end, 0x08)
        ach, pos = read_varint(data, pos, inner_end)
        if pos != inner_end:
            raise ValueError(L('编号记录含未知字段'))
        pos = field(data, pos, end, 0x10)
        stamp, pos = read_varint(data, pos, end)
        if pos != end:
            raise ValueError(L('成就记录含未知字段'))
        r = Record(ach, stamp)
        if encode_record(r) != data[start:end]:
            raise ValueError(L('记录不符合已验证的规范编码'))
        records.append(r)
    return records


def build_spool(data: bytes, plan: dict[int, int], replace: bool = False) -> bytes:
    records = parse_spool(data)
    existing = {r.id for r in records}
    if not replace and existing.intersection(plan):
        raise ValueError(L('计划包含已记录的成就；默认禁止覆盖'))
    # Preserve ordering and all untouched original records; no deduplication.
    updated = [Record(r.id, plan[r.id]) if replace and r.id in plan else r for r in records]
    updated.extend(Record(i, t) for i, t in plan.items() if i not in existing)
    result = b''.join(encode_record(r) for r in updated)
    if parse_spool(result) != updated:
        raise ValueError(L('写入结果未通过回读检查'))
    return result


def local_time(stamp: int) -> str:
    return dt.datetime.fromtimestamp(stamp).strftime('%Y-%m-%d %H:%M:%S')


def parse_time(value: str) -> int:
    timestamp = int(dt.datetime.strptime(value.strip(), '%Y-%m-%d %H:%M:%S').timestamp())
    if timestamp <= 0 or timestamp > 0xFFFFFFFF:
        raise ValueError(L('时间超出缓存范围'))
    if timestamp > int(dt.datetime.now().timestamp()):
        raise ValueError(L('不能使用未来时间'))
    return timestamp


class BinaryVDF:
    """Minimal strict reader of Steam's binary KeyValues achievement schema."""
    def __init__(self, data: bytes):
        if len(data) > 20_000_000:
            raise ValueError('Steam schema 过大')
        self.data = data
        self.pos = 0

    def take(self, n: int) -> bytes:
        if self.pos + n > len(self.data):
            raise ValueError('Steam schema 截断')
        b = self.data[self.pos:self.pos+n]
        self.pos += n
        return b

    def string(self) -> str:
        end = self.data.find(b'\0', self.pos)
        if end < 0:
            raise ValueError('Steam schema 字符串无终止符')
        val = self.data[self.pos:end].decode('utf-8', 'replace')
        self.pos = end + 1
        return val

    def object(self, depth=0):
        if depth > 50:
            raise ValueError('Steam schema 嵌套过深')
        result = {}
        while self.pos < len(self.data):
            typ = self.take(1)[0]
            if typ == 8:
                return result
            name = self.string()
            if typ == 0:
                val = self.object(depth+1)
            elif typ == 1:
                val = self.string()
            elif typ in (2, 3, 4, 6):
                val = struct.unpack('<I', self.take(4))[0]
            elif typ == 7:
                val = struct.unpack('<Q', self.take(8))[0]
            else:
                raise ValueError(f'不支持的 Steam schema 类型 {typ}')
            result[name] = val
        return result


def display_text(obj, fallback='') -> str:
    if isinstance(obj, dict):
        return str((obj.get('english') if tr('zh','en') == 'en' else obj.get('schinese') or obj.get('tchinese')) or obj.get('english') or obj.get('schinese') or fallback)
    return str(obj or fallback)


def numeric_id(api: str, appid: int | None = None) -> int | None:
    # This is a candidate mapping, not the index in a Steam sorted list.
    if appid in (582160,812140) and re.fullmatch(r'\d{3}', api) and int(api)>0:
        return int(api)
    m = re.fullmatch(r'AC[A-Za-z0-9_]*_Ach_(\d+)', api, re.I)
    return int(m.group(1)) if m and int(m.group(1)) > 0 else None


def schema_achievements(path: Path, appid: int) -> list[dict]:
    root = BinaryVDF(path.read_bytes()).object()
    game = root.get(str(appid))
    if not isinstance(game, dict):
        raise ValueError('该 schema 不属于当前 Steam AppID')
    achievements = []
    for stat in game.get('stats', {}).values():
        if not isinstance(stat, dict):
            continue
        for bit in stat.get('bits', {}).values():
            if not isinstance(bit, dict) or not bit.get('name'):
                continue
            api = str(bit['name'])
            display = bit.get('display', {})
            meta=localization.from_schema(appid,api,display.get('name'),display.get('desc'))
            achievements.append(localization.display({'api':api,'id':numeric_id(api,appid),**meta},tr('zh','en')))
    return unique_achievements(achievements)


def unique_achievements(rows: list[dict]) -> list[dict]:
    result = {r['api']: r for r in rows}
    ids = {}
    for r in result.values():
        i = r.get('id')
        if i is not None:
            ids[i] = ids.get(i, 0) + 1
    for r in result.values():
        if ids.get(r.get('id'), 0) > 1:
            r['id'] = None
    return sorted(result.values(), key=lambda r: (r.get('id') is None, r.get('id') or 0, r['api']))


def public_row(api: str, appid: int) -> dict:
    return localization.display({'api':api,'title_en':api,'id':numeric_id(api,appid)},tr('zh','en'))


def public_catalog(appid: int) -> list[dict]:
    item=PUBLIC_RANGES.get(appid)
    if not item:return []
    prefix,upper,excluded=item
    return [public_row(f'{prefix}{n}' if prefix else f'{n:03d}',appid) for n in range(1,upper+1) if n not in excluded]


def fetch_global(game: Game) -> list[dict]:
    rows=localization.public_fields(game.appid)
    return unique_achievements([localization.display(dict(r,id=numeric_id(r['api'],game.appid)),tr('zh','en')) for r in rows])


def read_catalog(path):
    try:
        result=json.loads(path.read_text(encoding='utf-8'))
        return result if isinstance(result,dict) else {}
    except (OSError,ValueError):return {}


def save_catalog(appid,rows):
    # Persist only public catalog data, never unlock status or account identifiers.
    data=read_catalog(CATALOG_CACHE)
    keys=('api','id','title_en','title_zh','description_en','description_zh','description_source')
    data[str(appid)]=[{k:r[k] for k in keys if k in r} for r in rows]
    CATALOG_CACHE.parent.mkdir(parents=True,exist_ok=True)
    temp=CATALOG_CACHE.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    temp.replace(CATALOG_CACHE)


def existing(paths):
    out = []
    for p in paths:
        try:
            p = Path(p).resolve()
            if p.exists() and p not in out:
                out.append(p)
        except OSError:
            pass
    return out


def registry_path(keys):
    if os.name != 'nt':
        return []
    import winreg
    values = []
    for hive, key, val in keys:
        try:
            with winreg.OpenKey(hive, key) as h:
                values.append(Path(winreg.QueryValueEx(h, val)[0]))
        except (OSError, TypeError):
            pass
    return values


def roots():
    profile = Path.home()
    local = Path(os.environ.get('LOCALAPPDATA', profile/'AppData'/'Local'))
    dirs = [Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)'))]
    drives = []
    if os.name == 'nt':
        import winreg
        drives = existing(f'{c}:/' for c in 'CDEFGHIJKLMNOPQRSTUVWXYZ')
        steam = registry_path([(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam', 'SteamPath'),
            (winreg.HKEY_LOCAL_MACHINE, r'Software\WOW6432Node\Valve\Steam', 'InstallPath')])
        ubi = registry_path([(winreg.HKEY_LOCAL_MACHINE, r'Software\WOW6432Node\Ubisoft\Launcher', 'InstallDir'),
            (winreg.HKEY_LOCAL_MACHINE, r'Software\Ubisoft\Launcher', 'InstallDir')])
    else:
        steam, ubi = [], []
    steam += [d/'Steam' for d in dirs+drives]
    ubi += [d/'Ubisoft Game Launcher' for d in drives+dirs] + [d/'Ubisoft'/'Ubisoft Game Launcher' for d in dirs+drives]
    spool_roots = existing([local/'Ubisoft Game Launcher'/'spool', profile/'AppData'/'Local'/'Ubisoft Game Launcher'/'spool'])
    return existing(steam), existing(ubi), spool_roots


def scan():
    steam, ubi, spools = roots()
    libraries = list(steam)
    for root in steam:
        file = root/'steamapps'/'libraryfolders.vdf'
        if file.is_file():
            text = file.read_text(encoding='utf-8', errors='replace')
            libraries.extend(Path(p.replace('\\\\','\\')) for p in re.findall(r'"path"\s+"([^"\n]+)"', text))
    libraries = existing(libraries)
    schema_dirs = existing(root/'appcache'/'stats' for root in steam)
    save_dirs = existing(root/'savegames' for root in ubi)
    spool_files = []
    for root in spools:
        try:
            for profile in root.iterdir():
                if profile.is_dir():
                    spool_files.extend(p for p in profile.glob('*.spool') if p.is_file() and p.stem.isdigit())
        except OSError:
            pass
    result = {}
    for game in GAMES:
        all_ids = game.steam_ids + game.other_ids
        saves = []
        for root in save_dirs:
            try:
                for profile in root.iterdir():
                    saves.extend(p for i in all_ids if (p := profile/str(i)).is_dir())
            except OSError:
                pass
        result[game.appid] = {
            'installed': any((d/'steamapps'/f'appmanifest_{game.appid}.acf').is_file() for d in libraries),
            'schemas': existing(d/f'UserGameStatsSchema_{game.appid}.bin' for d in schema_dirs),
            'spools': sorted([p for p in spool_files if int(p.stem) in all_ids],
                            key=lambda p:(int(p.stem) not in game.steam_ids, -p.stat().st_mtime)),
            'saves': existing(saves)}
    return result, steam, ubi, spools


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_export(source: Path, original: bytes, plan: dict[int,int], replace: bool) -> tuple[Path, bytes]:
    result = build_spool(original, plan, replace)
    OUTPUT.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=f'{source.stem}_{dt.datetime.now():%Y%m%d_%H%M%S}_', dir=OUTPUT))
    (folder/'original.spool.bak').write_bytes(original)
    target = folder/source.name
    target.write_bytes(result)
    if target.read_bytes() != result:
        raise OSError(L('导出文件校验失败'))
    (folder/'manifest.json').write_text(json.dumps({'filename':source.name,
        'original_sha256':sha(original), 'patched_sha256':sha(result),
        'plan': {str(i):local_time(t) for i,t in plan.items()}, 'replace_existing':replace},
        ensure_ascii=False, indent=2), encoding='utf-8')
    return folder, result


def apply_local(source: Path, snapshot: bytes, result: bytes) -> None:
    if not source.is_file() or source.suffix.lower() != '.spool' or source.read_bytes() != snapshot:
        raise ValueError(L('源缓存已改变；重新扫描并预览后再试'))
    # Verify exact destination and preserve backup outside account data first.
    parse_spool(result)
    fd, name = tempfile.mkstemp(prefix='.ac_patch_', suffix='.tmp', dir=source.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(result)
            f.flush()
            os.fsync(f.fileno())
        if source.read_bytes() != snapshot:
            raise ValueError(L('同步进程同时修改了缓存；已取消'))
        os.replace(temp, source)
        if source.read_bytes() != result:
            raise OSError(L('替换后验证不一致，可能被客户端重新写入'))
    finally:
        if temp.exists():
            temp.unlink()


def seed_catalog(result) -> dict:
    cache = {}
    for game in GAMES:
        for schema in result[game.appid]['schemas']:
            try:
                rows = schema_achievements(schema, game.appid)
                if rows:
                    cache[str(game.appid)] = rows
                    break
            except (OSError, ValueError):
                continue
    return cache


def gui(smoke=False):
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    root = tk.Tk()
    if smoke: root.withdraw()
    root.title(L('AC Achievement Workbench | 刺客信条成就工作台') + '  v' + VERSION)
    root.geometry('1220x800')
    root.minsize(1000, 690)
    root.configure(bg='#eef1f5')
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('.', font=('Microsoft YaHei UI', 10), background='#eef1f5')
    style.configure('TFrame', background='#eef1f5')
    style.configure('Card.TFrame', background='#ffffff')
    style.configure('TLabel', background='#eef1f5', foreground='#172435')
    style.configure('Card.TLabel', background='#ffffff', foreground='#172435')
    style.configure('Muted.TLabel', background='#ffffff', foreground='#64748b')
    style.configure('Title.TLabel', font=('Microsoft YaHei UI', 19, 'bold'), background='#eef1f5')
    style.configure('Accent.TButton', background='#234D68', foreground='white', padding=8)
    style.map('Accent.TButton', background=[('active','#326887'),('disabled','#a8b6c4')])
    style.configure('Treeview', rowheight=30, font=('Microsoft YaHei UI', 10), background='white', fieldbackground='white')
    style.configure('Treeview.Heading', font=('Microsoft YaHei UI', 10, 'bold'), background='#e1e8ef')
    style.configure('TButton', padding=6)

    stats, _, _, _ = scan()
    seed=read_catalog(SEED)
    cached=read_catalog(CATALOG_CACHE)
    online={int(k):v for k,v in cached.items() if k.isdigit() and isinstance(v,list)}
    catalog_busy=False
    source_name = tk.StringVar()
    game_title = tk.StringVar(value=L('请选择游戏'))
    info = tk.StringVar(value=L('扫描完成。选择左侧游戏查看详情。'))
    status = tk.StringVar(value=L('只读扫描完成，尚未修改任何文件。'))
    query = tk.StringVar()
    timestamp = tk.StringVar(value=dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    interval = tk.StringVar(value='0')
    consent = tk.BooleanVar(value=False)
    replace = tk.BooleanVar(value=False)
    only_locked = tk.BooleanVar(value=False)
    current = {'game':None,'rows':[], 'spool':None, 'data':None, 'plan':{}, 'locations':[], 'records':{}, 'tree_ids':{}, 'schema_status':''}

    head = ttk.Frame(root, padding=(18,12))
    head.pack(fill='x')
    ttk.Label(head,text=L('刺客信条 · 成就工作台'),style='Title.TLabel').pack(side='left')
    ttk.Label(head,text=tr('Steam / Ubisoft Connect · 成就工具','Steam / Ubisoft Connect · Achievement tools'),foreground='#64748b').pack(side='left',padx=16)
    ttk.Button(head,text=L('重新扫描'),command=lambda:rescan()).pack(side='right')
    ttk.Button(head,text=tr('更新全部成就要求','Refresh all requirements'),command=lambda:fetch_all()).pack(side='right',padx=6)
    ttk.Button(head,text=tr('English','中文'),command=lambda:switch_language()).pack(side='right',padx=6)
    body = ttk.PanedWindow(root, orient='horizontal')
    body.pack(fill='both',expand=True,padx=16,pady=(0,8))
    left = ttk.Frame(body,style='Card.TFrame',padding=10)
    right = ttk.Frame(body,style='Card.TFrame',padding=13)
    body.add(left,weight=1); body.add(right,weight=4)
    ttk.Label(left,text=L('系列游戏（含未安装）'),style='Card.TLabel',font=('Microsoft YaHei UI',12,'bold')).pack(anchor='w',pady=(0,8))
    game_tree = ttk.Treeview(left,columns=('state',),show='tree headings',selectmode='browse',height=20)
    game_tree.heading('#0',text=L('游戏')); game_tree.heading('state',text=L('本机'))
    game_tree.column('#0',width=220,minwidth=160);game_tree.column('state',width=83,minwidth=70,anchor='center')
    game_tree.pack(fill='both',expand=True)

    ttk.Label(right,textvariable=game_title,style='Card.TLabel',font=('Microsoft YaHei UI',16,'bold')).pack(anchor='w')
    ttk.Label(right,textvariable=info,style='Muted.TLabel',wraplength=800).pack(anchor='w',pady=(4,8))
    row = ttk.Frame(right,style='Card.TFrame');row.pack(fill='x',pady=(0,8))
    ttk.Label(row,text=L('成就缓存'),style='Card.TLabel').pack(side='left',padx=(0,8))
    spool_box = ttk.Combobox(row,textvariable=source_name,state='readonly')
    spool_box.pack(side='left',fill='x',expand=True)
    ttk.Button(row,text=L('选择 .spool'),command=lambda:choose_spool()).pack(side='left',padx=(6,0))
    ttk.Button(row,text=L('查看存档'),command=lambda:show_saves()).pack(side='left',padx=(6,0))

    tools = ttk.Frame(right,style='Card.TFrame');tools.pack(fill='x',pady=(0,8))
    ttk.Entry(tools,textvariable=query,width=23).pack(side='left')
    ttk.Checkbutton(tools,text=L('仅未记录'),variable=only_locked,command=lambda:render_rows()).pack(side='left',padx=6)
    ttk.Button(tools,text=L('选择全部未记录'),command=lambda:select_locked()).pack(side='left')
    data_tools=ttk.Frame(right,style='Card.TFrame');data_tools.pack(fill='x',pady=(0,8))
    ttk.Button(data_tools,text=L('导入 Steam schema'),command=lambda:import_schema()).pack(side='left',padx=(0,4))
    ttk.Button(data_tools,text=L('联网读取 Steam 列表'),command=lambda:fetch()).pack(side='left')
    ttk.Button(data_tools,text=L('官方成就页'),command=lambda:open_page()).pack(side='left',padx=4)
    ttk.Button(data_tools,text=tr('免安装 Steam 模式','Steam mode (no install)'),style='Accent.TButton',
        command=lambda:open_steam()).pack(side='right')

    table_frame = ttk.Frame(right,style='Card.TFrame');table_frame.pack(fill='both',expand=True)
    tree = ttk.Treeview(table_frame,columns=('id','title','status','time','api'),show='headings',selectmode='extended')
    for col, title, width in [('id',L('候选 ID'),72),('title',L('成就'),220),('status',L('本地状态'),100),('time',L('时间 / 计划'),172),('api',L('Steam 内部名称'),180)]:
        tree.heading(col,text=title);tree.column(col,width=width,minwidth=60,anchor='w')
    vs = ttk.Scrollbar(table_frame,orient='vertical',command=tree.yview); tree.configure(yscrollcommand=vs.set)
    tree.pack(side='left',fill='both',expand=True);vs.pack(side='right',fill='y')
    tree.tag_configure('planned',foreground='#205e91');tree.tag_configure('unmapped',foreground='#a86422')
    desc = tk.StringVar(value=L('选择一项查看说明；Ctrl / Shift 可多选。'))
    ttk.Label(right,textvariable=desc,style='Muted.TLabel',wraplength=800).pack(anchor='w',pady=(5,9))
    settings = ttk.Frame(right,style='Card.TFrame');settings.pack(fill='x')
    ttk.Label(settings,text=L('本地时间'),style='Card.TLabel').pack(side='left')
    ttk.Entry(settings,textvariable=timestamp,width=23).pack(side='left',padx=6)
    ttk.Label(settings,text=L('间隔（秒）'),style='Card.TLabel').pack(side='left',padx=(6,0))
    ttk.Entry(settings,textvariable=interval,width=8).pack(side='left',padx=6)
    ttk.Button(settings,text=L('加入计划'),style='Accent.TButton',command=lambda:add_plan()).pack(side='left')
    ttk.Button(settings,text=L('清空计划'),command=lambda:clear_plan()).pack(side='left',padx=6)
    flags=ttk.Frame(right,style='Card.TFrame');flags.pack(fill='x',pady=(8,0))
    ttk.Checkbutton(flags,text=L('允许重写本地已有时间'),variable=replace).pack(side='left')
    ttk.Checkbutton(flags,text=L('我已核对候选 Ubi ID 映射'),variable=consent).pack(side='left',padx=12)
    buttons=ttk.Frame(right,style='Card.TFrame');buttons.pack(fill='x',pady=(8,0))
    ttk.Button(buttons,text=L('导入/修正 ID 映射'),command=lambda:import_mapping()).pack(side='left')
    ttk.Button(buttons,text=L('预览并导出副本'),style='Accent.TButton',command=lambda:export(False)).pack(side='right')
    ttk.Button(buttons,text=L('备份并写入选中缓存'),command=lambda:export(True)).pack(side='right',padx=6)

    foot=ttk.Label(root,textvariable=status,padding=(18,4),wraplength=1150,foreground='#415c71');foot.pack(fill='x',side='bottom')

    def populate_games():
        sel=game_tree.selection()
        game_tree.delete(*game_tree.get_children())
        for g in GAMES:
            data=stats[g.appid]
            label = L('已安装') if data['installed'] else (L('有缓存') if data['spools'] else (L('有存档') if data['saves'] else '—'))
            game_tree.insert('', 'end', iid=str(g.appid),text=game_name(g),values=(label,))
        if sel and game_tree.exists(sel[0]): game_tree.selection_set(sel[0])

    def switch_language():
        if current['plan'] and not messagebox.askyesno(tr('切换语言','Switch language'),tr('切换语言会清空当前的未应用计划，继续吗？','Switching language discards the current unapplied plan. Continue?')):
            return
        target=tr('en','zh')
        try:
            PREFERENCES.write_text(json.dumps({'language':target}),encoding='utf-8')
            command=[sys.executable,'--lang',target] if getattr(sys,'frozen',False) else [sys.executable,str(Path(__file__).resolve()),'--lang',target]
            subprocess.Popen(command)
            root.destroy()
        except OSError as e:
            messagebox.showerror(tr('切换失败','Language switch failed'),str(e))

    def rescan():
        nonlocal stats
        stats,_,_,_=scan();populate_games()
        if current['game']: load_game(current['game'])
        status.set(L('已重新扫描 Steam 库、成就定义以及 Ubisoft 存档与缓存。'))

    def load_game(g):
        current.update(game=g,rows=[],spool=None,data=None,plan={},records={}, locations=stats[g.appid]['spools'],schema_status=L('未获取'))
        consent.set(False);replace.set(False);game_title.set(game_name(g))
        for schema in stats[g.appid]['schemas']:
            try:
                current['rows']=schema_achievements(schema,g.appid)
                if current['rows']: current['schema_status']=L('本机 Steam schema');break
            except (OSError,ValueError): pass
        catalog=online.get(g.appid,seed.get(str(g.appid),[]))
        if not current['rows'] and catalog:
            current['rows']=[localization.display(r,tr('zh','en')) for r in catalog];current['schema_status']=tr('本地中文成就目录','Local achievement catalog')
        elif catalog:
            by_api={r['api']:r for r in catalog}
            current['rows']=[localization.merge_display(r,by_api.get(r['api']),tr('zh','en')) for r in current['rows']]
        if not current['rows'] and g.appid in PUBLIC_RANGES:
            current['rows']=public_catalog(g.appid);current['schema_status']=L('随附 Steam 官方公共 API 编号（英文内部名）')
        if g.no_achievements and not current['rows']:current['schema_status']=L('未见 Steam 成就支持')
        spool_box['values']=[str(p) for p in current['locations']]
        if current['locations']:
            spool_box.current(0);load_spool(current['locations'][0])
        else:
            source_name.set(L('未找到缓存；可手动选择')); update_info();render_rows()
        status.set(L('选中的游戏尚未被修改。Steam 列表中的候选 ID 必须与 Ubisoft 编号相符。'))

    def update_info():
        g=current['game']
        if g is None:return
        s=stats[g.appid]; rec=len(current['records']); p=current['spool']
        variant=L('未选择缓存') if not p else (L('Steam 候选缓存') if p.stem.isdigit() and int(p.stem) in g.steam_ids else L('非 Steam / 未识别缓存（仅可导出）'))
        ids=", ".join(map(str,g.steam_ids)) or tr('无','None')
        info.set(f'App {g.appid}  |  Ubisoft Steam IDs: {ids}  |  {variant}\n'+tr(f'{current["schema_status"]}：{len(current["rows"])} 项；本地已记录 {rec} 个 ID；发现游戏存档目录 {len(s["saves"])} 个。',f'{current["schema_status"]}: {len(current["rows"])} achievements; {rec} recorded IDs; {len(s["saves"])} save folders.'))

    def load_spool(p):
        current.update(spool=p,data=None,records={},plan={});consent.set(False)
        try:
            data=p.read_bytes();records=parse_spool(data)
            current.update(data=data,records={r.id:r.timestamp for r in records})
            status.set(tr(f'成功解析 {len(records)} 条缓存记录，文件长度 {len(data)} 字节。',f'Parsed {len(records)} cache records ({len(data)} bytes).'))
        except (OSError,ValueError) as e: status.set(tr(f'不支持或无法读取该缓存：{e}',f'Unsupported or unreadable cache: {e}'))
        update_info();render_rows()

    def on_game(_=None):
        sel=game_tree.selection()
        if sel:load_game(next(g for g in GAMES if g.appid==int(sel[0])))

    def choose_spool():
        if not current['game']:return
        name=filedialog.askopenfilename(filetypes=[('Ubisoft achievement spool','*.spool')])
        if name:
            p=Path(name);source_name.set(str(p));load_spool(p)

    def show_saves():
        if not current['game']:return
        paths=stats[current['game'].appid]['saves']
        messagebox.showinfo(L('找到的普通存档（不修改）'),'\n'.join(map(str,paths)) if paths else L('未找到普通存档目录。'))

    def shown_rows():
        rows=current['rows']
        known={r.get('id') for r in rows}
        rows=rows+[{'id':i,'title':tr(f'本地缓存记录 #{i}',f'Local cache record #{i}'),'api':f'local:{i}','description':tr('Steam 列表中未匹配；只为检查显示，不作为解锁目标。','Not in the Steam catalog; inspection only, not an editing target.')} for i in current['records'] if i not in known]
        q=query.get().strip().lower()
        return [r for r in rows if (not q or q in (' '.join((str(r.get('id')),r['title'],r['api'],r.get('description','')))).lower()) and (not only_locked.get() or r.get('id') not in current['records'])]

    def render_rows():
        tree.delete(*tree.get_children());current['tree_ids']={}
        for n,r in enumerate(shown_rows()):
            id=r.get('id');planned=id in current['plan'];logged=id in current['records']
            state=L('待写入') if planned else (L('已记录') if logged else (L('未映射') if id is None else L('未记录')))
            t=local_time(current['plan'][id]) if planned else local_time(current['records'][id]) if logged else '—'
            iid=str(n);current['tree_ids'][iid]=r
            tree.insert('','end',iid=iid,values=(id if id is not None else '—',r['title'],state,t,r['api']),tags=('planned',) if planned else ('unmapped',) if id is None else ())

    def select_locked():
        ids=[i for i,r in current['tree_ids'].items() if r.get('id') is not None and r.get('id') not in current['records'] and not r['api'].startswith('local:')]
        if ids:tree.selection_set(ids)

    def import_schema():
        g=current['game']
        if not g:return
        name=filedialog.askopenfilename(filetypes=[('Steam binary schema','*.bin')])
        if not name:return
        try:
            rows=schema_achievements(Path(name),g.appid)
            if not rows:raise ValueError(L('没有成就定义'))
            current.update(rows=rows,plan={},schema_status=L('手动导入 Steam schema'));consent.set(False);update_info();render_rows()
        except (OSError,ValueError) as e:messagebox.showerror(L('导入失败'),str(e))

    def import_mapping():
        if not current['game'] or not current['rows']:return
        name=filedialog.askopenfilename(filetypes=[('JSON 映射','*.json')])
        if not name:return
        try:
            obj=json.loads(Path(name).read_text(encoding='utf-8'))
            if obj.get('appid')!=current['game'].appid:raise ValueError(L('AppID 不匹配'))
            mapping=obj['mapping'];rows=[dict(r) for r in current['rows']]
            for r in rows:
                if r['api'] in mapping:
                    val=mapping[r['api']]
                    if type(val) is not int or not 1<=val<=0xFFFFFFFF:raise ValueError(L('非法 Ubisoft 成就 ID'))
                    r['id']=val
            current.update(rows=unique_achievements(rows),plan={});consent.set(False);render_rows();status.set(L('映射已加载，请核对 ID 再建立计划。'))
        except (OSError,ValueError,KeyError,TypeError) as e:messagebox.showerror(L('导入失败'),str(e))

    def fetch():
        nonlocal catalog_busy
        g=current['game']
        if not g:return
        if catalog_busy:
            status.set(tr('成就目录正在更新，请稍候。','Catalog refresh already running.'));return
        catalog_busy=True
        status.set(tr(f'正在读取 Steam App {g.appid} 公共成就列表（不发送账号或存档）…',f'Fetching public catalog for Steam app {g.appid}; no account or save data sent…'))
        def done(rows,error):
            nonlocal catalog_busy
            catalog_busy=False
            if error:status.set(tr(f'Steam 公共列表获取失败：{error}。可用本机 schema 或官方成就页。',f'Steam catalog request failed: {error}. Use the local schema or official page.'));return
            if not rows:
                status.set(L('Steam 公共接口没有返回成就；保留现有目录，请通过官方成就页核实。'));return
            online[g.appid]=rows
            try:save_catalog(g.appid,rows)
            except OSError:pass
            if current['game']==g:
                by_api={r['api']:r for r in current['rows']}
                current.update(rows=unique_achievements([localization.merge_display(by_api.get(r['api'],r),r,tr('zh','en')) for r in rows]),plan={},schema_status=tr('Steam 公共成就目录（中文要求）','Steam public achievement catalog'));consent.set(False);update_info();render_rows()
            translated=sum(bool(r.get('description_zh')) for r in rows)
            status.set(tr(f'Steam 返回 {len(rows)} 项；中文要求 {translated}/{len(rows)}。缺少翻译时显示原文，不编造条件。',f'Steam returned {len(rows)} definitions; Chinese requirements {translated}/{len(rows)}. Missing translations retain original text.'))
        def worker():
            try:rows=fetch_global(g);root.after(0,lambda:done(rows,None))
            except Exception as exc:msg=str(exc);root.after(0,lambda:done([],msg))
        threading.Thread(target=worker,daemon=True).start()

    def fetch_all():
        nonlocal catalog_busy
        if catalog_busy:return
        if not messagebox.askyesno(tr('更新全部成就要求','Refresh all requirements'),tr('从 Steam 官方公共接口更新所有支持的游戏名称和要求，并保存离线目录。只发送游戏 AppID 和语言，不发送账号或存档；是否继续？','Update names and requirements for all supported games from the public Steam API and save an offline catalog? Only game AppIDs and languages are sent; no accounts or saves.')):return
        catalog_busy=True
        games=[g for g in GAMES if not g.no_achievements]
        status.set(tr('正在逐个更新公共目录…','Refreshing public catalogs…'))
        def done(results,failed):
            nonlocal catalog_busy
            catalog_busy=False
            for game,rows in results:
                online[game.appid]=rows
                try:save_catalog(game.appid,rows)
                except OSError:pass
                if current['game']==game:
                    existing={r['api']:r for r in current['rows']}
                    for row in rows:
                        api=row['api'];existing[api]=localization.merge_display(existing.get(api,row),row,tr('zh','en'))
                    current['rows']=unique_achievements(list(existing.values()))
                    update_info();render_rows()
            count=sum(len(rows) for _,rows in results);translated=sum(bool(row.get('description_zh')) for _,rows in results for row in rows)
            status.set(tr(f'更新完成：{len(results)}/{len(games)} 部游戏，{translated}/{count} 项中文要求；失败 {len(failed)} 部。未获取的目录保留原值。',f'Refreshed {len(results)}/{len(games)} games; {translated}/{count} Chinese requirements; {len(failed)} failed. Previous catalogs retained.'))
        def work():
            results=[];failed=[]
            for i,game in enumerate(games,1):
                root.after(0,lambda i=i,game=game:status.set(tr(f'正在更新 {i}/{len(games)}：{game_name(game)}',f'Refreshing {i}/{len(games)}: {game_name(game)}')))
                try:
                    rows=fetch_global(game)
                    if rows:results.append((game,rows))
                    else:failed.append(game.appid)
                except (OSError,ValueError,TypeError):failed.append(game.appid)
            root.after(0,lambda:done(results,failed))
        threading.Thread(target=work,daemon=True).start()

    def open_page():
        if current['game']:webbrowser.open(f'https://steamcommunity.com/stats/{current["game"].appid}/achievements/?l={tr("schinese","english")}')

    def open_steam(smoke_window=False):
        if not current['game']:return
        from steam_mode_gui import open_steam_mode
        steam_roots,_,_=roots()
        return open_steam_mode(root,current['game'],steam_roots,current['rows'],
            len(current['locations']),lambda data:BinaryVDF(data).object(),smoke_window)

    def add_plan():
        if current['data'] is None:messagebox.showwarning(L('缺少缓存'),L('先读取可验证的 .spool 文件。'));return
        try:
            start=parse_time(timestamp.get());step=int(interval.get())
            if not 0<=step<=86400:raise ValueError(L('间隔必须为 0–86400 秒'))
            picks=[current['tree_ids'][i] for i in tree.selection()]
            if not picks:raise ValueError(L('请选择至少一项成就'))
            if any(r.get('id') is None or r['api'].startswith('local:') for r in picks):raise ValueError(L('选择中含未映射成就或纯本地记录'))
            if not replace.get() and any(r['id'] in current['records'] for r in picks):raise ValueError(L('选择中包含已有记录，请取消选择或启用重写选项'))
            plan=dict(current['plan']); now=int(dt.datetime.now().timestamp())
            for n,r in enumerate(picks):
                when=start+n*step
                if when>now:raise ValueError(L('批量时间超过当前时间'))
                plan[r['id']]=when
            build_spool(current['data'],plan,replace.get())
            current['plan']=plan;render_rows();status.set(tr(f'已预览 {len(plan)} 项计划，原始缓存尚未改动。',f'Previewed {len(plan)} planned entries. Original cache unchanged.'))
        except (ValueError,OverflowError,OSError) as e:messagebox.showwarning(L('计划无效'),str(e))

    def clear_plan():
        current['plan']={};render_rows();status.set(L('计划已清空，未修改文件。'))

    def export(apply):
        g=current['game'];p=current['spool'];data=current['data'];plan=current['plan']
        if not g or not p or data is None or not plan:messagebox.showwarning(L('缺少计划'),L('先加载游戏与缓存，再选择成就并加入计划。'));return
        if not consent.get():messagebox.showwarning(L('映射未确认'),L('Steam 内部名的数字后缀只是候选 ID。请与 Ubisoft 成就编号核对后勾选确认。'));return
        if apply and (not p.stem.isdigit() or int(p.stem) not in g.steam_ids or p.suffix.lower()!='.spool' or p.parent.parent.name.lower()!='spool'):
            messagebox.showwarning(L('不允许写入'),L('只有选定游戏的 Steam 候选缓存可以直接写入。其它文件仅可导出副本。'));return
        try:
            patched=build_spool(data,plan,replace.get())
            if p.read_bytes()!=data:raise ValueError(L('原文件已改变；请重新加载，避免覆盖客户端更新。'))
            summary=f'{game_name(g)}\n'+tr(f'原始：{len(data)} 字节；新文件：{len(patched)} 字节；计划 {len(plan)} 项。\n',f'Original: {len(data)} bytes; output: {len(patched)} bytes; {len(plan)} planned entries.\n')+ '\n'.join(f'#{i}: {local_time(t)}' for i,t in list(plan.items())[:12])
            if len(plan)>12:summary+=tr(f'\n另有 {len(plan)-12} 项。',f'\nPlus {len(plan)-12} more entries.')
            if apply:summary+=tr('\n\n将备份并写入原始缓存。服务器可能忽略、覆盖或拒绝本地记录；Steam 显示时间不保证与缓存时间一致。该变更可能违反平台规则。','\n\nThis backs up and replaces the selected local cache. Servers may ignore, overwrite or reject it. Steam timestamps may differ. Changes may violate platform rules.')
            else:summary+=tr('\n\n只生成独立副本，不修改游戏或账号。','\n\nCreates a separate copy only. No game or account files are modified.')
            if not messagebox.askyesno(L('确认操作'),summary):return
            folder,result=make_export(p,data,plan,replace.get())
            if apply:
                apply_local(p,data,result);load_spool(p);status.set(tr(f'本地缓存已写入并回读。备份：{folder}；服务器同步未验证。',f'Local cache written and checked. Backup: {folder}. Server synchronization is unverified.'))
            else:status.set(tr(f'已导出副本及原始备份：{folder}，未修改游戏文件。',f'Exported a copy and original backup: {folder}. No game files changed.'))
            messagebox.showinfo(L('完成'),status.get())
            if os.name=='nt':os.startfile(folder)
        except (OSError,ValueError) as e:messagebox.showerror(L('操作失败'),str(e))

    def selected(_=None):
        sel=tree.selection()
        if sel:
            r=current['tree_ids'].get(sel[0],{});desc.set(tr('成就要求：','Requirement: ')+(r.get('description') or tr('暂无要求','Unavailable')))
    game_tree.bind('<<TreeviewSelect>>',on_game)
    tree.bind('<<TreeviewSelect>>',selected)
    spool_box.bind('<<ComboboxSelected>>',lambda _:load_spool(Path(source_name.get())))
    query.trace_add('write',lambda *_:render_rows())
    populate_games()
    preferred=next((g for g in GAMES if stats[g.appid]['installed']),GAMES[-1]);game_tree.selection_set(str(preferred.appid));game_tree.see(str(preferred.appid))
    if smoke:
        def finish():
            load_game(preferred)
            print(f'GUI smoke: {preferred.appid}; {len(current["rows"])} rows; {len(current["records"])} local ids')
            steam_window=open_steam(True)
            if steam_window:steam_window.destroy()
            root.destroy()
        root.after(100,finish)
    root.mainloop()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--diagnose',action='store_true',help='只读扫描并输出摘要')
    parser.add_argument('--seed',action='store_true',help='将本地 Steam schema 的公开成就定义导出到项目目录')
    parser.add_argument('--lang',choices=('auto','zh','en'),default='auto',help='UI language')
    parser.add_argument('--smoke',action='store_true',help='隐藏窗口初始化检查并退出')
    parser.add_argument('--steam-worker',nargs=2,metavar=('REQUEST','RESPONSE'),help=argparse.SUPPRESS)
    parser.add_argument('--steam-diagnose',type=int,metavar='APPID',help='Steam local diagnostic; no session or account changes')
    args=parser.parse_args()
    if args.steam_worker:
        import steam_bridge as bridge
        steam_roots,_,_=roots()
        request,response=map(Path,args.steam_worker)
        bridge.run_worker(request,response,steam_roots,lambda data:BinaryVDF(data).object())
        return
    if args.steam_diagnose is not None:
        import steam_bridge as bridge
        if args.steam_diagnose not in bridge.APP_IDS:parser.error('Unsupported AppID')
        steam_roots,_,_=roots()
        _,source=bridge.suggested_account(steam_roots)
        perms=bridge.local_permissions(args.steam_diagnose,steam_roots,lambda data:BinaryVDF(data).object())
        print(json.dumps({'appid':args.steam_diagnose,'account_detection':source,
            'local_accounts':len({r['steamid'] for root in steam_roots for r in bridge.login_accounts(root)}),
            'installed':bridge.installed(args.steam_diagnose,steam_roots),
            'schema_entries':len(perms),'protected':sum(v>0 for v in perms.values()),
            'client_writable':sum(v==0 for v in perms.values()),
            'unknown':sum(v<0 for v in perms.values()),'runtime_verified':bridge.find_runtime(steam_roots) is not None,
            'session_opened':False},indent=2))
        return
    lang=args.lang
    if lang=='auto':
        try:
            saved=json.loads(PREFERENCES.read_text(encoding='utf-8')).get('language')
            if saved in ('zh','en'):lang=saved
        except (OSError,ValueError,TypeError):pass
    configure(lang)
    if args.seed or args.diagnose:
        report,*_=scan();cache=seed_catalog(report)
        if args.seed:
            existing_seed=read_catalog(SEED)
            existing_seed.update(cache)
            SEED.write_text(json.dumps(existing_seed,ensure_ascii=False,indent=2),encoding='utf-8')
        for g in GAMES:
            s=report[g.appid];counts=[]
            for p in s['spools']:
                try:counts.append(f'{p.name}={len(parse_spool(p.read_bytes()))} records')
                except (OSError,ValueError):counts.append(f'{p.name}=unsupported')
            print(f'{g.appid:>8} {g.title}: installed={s["installed"]} schemas={len(s["schemas"])} local_achievements={len(cache.get(str(g.appid),[]))} public_achievements={len(public_catalog(g.appid))} saves={len(s["saves"])} spools={", ".join(counts)}')
        return
    gui(args.smoke)


if __name__=='__main__':main()
