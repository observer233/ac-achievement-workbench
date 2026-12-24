"""User-interface localization. No account or game data is stored here."""
from __future__ import annotations
import locale

LANG = 'zh'

def configure(language: str = 'auto') -> str:
    global LANG
    system = (locale.getlocale()[0] or '').lower()
    LANG = ('zh' if system.startswith('zh') else 'en') if language == 'auto' else language
    return LANG

def tr(zh: str, en: str) -> str:
    return en if LANG == 'en' else zh

EN_GAME_NAMES = {
    15100: "Assassin's Creed (Director's Cut)", 33230: "Assassin's Creed II",
    48190: 'Brotherhood', 201870: 'Revelations', 208480: 'Assassin’s Creed III',
    260210: 'Liberation HD', 242050: 'Black Flag', 277590: 'Freedom Cry',
    289650: 'Unity', 311560: 'Rogue', 368500: 'Syndicate',
    354380: 'Chronicles: China', 359610: 'Chronicles: India', 359600: 'Chronicles: Russia',
    582160: 'Origins', 812140: 'Odyssey', 911400: 'Assassin’s Creed III Remastered',
    2208920: 'Valhalla', 3035570: 'Mirage', 3159330: 'Shadows', 3751950: 'Black Flag Resynced',
}

def game_name(game):
    return EN_GAME_NAMES.get(game.appid, game.title) if LANG == 'en' else game.title

STRINGS = {
    'AC Achievement Workbench | 刺客信条成就工作台': 'AC Achievement Workbench',
    '请选择游戏':'Choose a game', '扫描完成。选择左侧游戏查看详情。':'Scan complete. Choose a game on the left.',
    '只读扫描完成，尚未修改任何文件。':'Read-only scan completed. No files changed.',
    '刺客信条 · 成就工作台':'AC Achievement Workbench',
    'Steam / Ubisoft Connect  •  本地缓存工具':'Steam / Ubisoft Connect  •  Local cache tool',
    '重新扫描':'Rescan', '系列游戏（含未安装）':'Game catalog', '游戏':'Game', '本机':'Local',
    '成就缓存':'Cache', '选择 .spool':'Select .spool', '查看存档':'Save folders',
    '仅未记录':'Missing only', '选择全部未记录':'Select all missing',
    '导入 Steam schema':'Import Steam schema', '联网读取 Steam 列表':'Fetch Steam catalog',
    '官方成就页':'Official achievements', '候选 ID':'Candidate ID', '成就':'Achievement',
    '本地状态':'Local state', '时间 / 计划':'Time / planned', 'Steam 内部名称':'Steam API name',
    '选择一项查看说明；Ctrl / Shift 可多选。':'Select a row for details; Ctrl / Shift for multi-selection.',
    '本地时间':'Local time', '间隔（秒）':'Interval (s)', '加入计划':'Add to plan', '清空计划':'Clear plan',
    '允许重写本地已有时间':'Allow replacing local timestamps',
    '我已核对候选 Ubi ID 映射':'I have verified candidate Ubi IDs',
    '导入/修正 ID 映射':'Import / correct ID map', '预览并导出副本':'Preview & export copy',
    '备份并写入选中缓存':'Back up & apply to cache', '已安装':'Installed', '有缓存':'Cache', '有存档':'Saves',
    '已重新扫描 Steam 库、成就定义以及 Ubisoft 存档与缓存。':'Rescanned Steam libraries, schemas, Ubisoft saves and caches.',
    '未获取':'Unavailable', '本机 Steam schema':'Local Steam schema',
    '随附 Steam schema 目录':'Bundled Steam API ID snapshot', 'Steam 公共 API':'Steam public API',
    '随附 Steam 官方公共 API 编号（英文内部名）':'Bundled public Steam API IDs',
    '未见 Steam 成就支持':'No Steam achievements identified', '未找到缓存；可手动选择':'No local cache; select manually',
    '选中的游戏尚未被修改。Steam 列表中的候选 ID 必须与 Ubisoft 编号相符。':'No files changed. Candidate IDs must match Ubisoft achievement IDs.',
    '未选择缓存':'No cache selected', 'Steam 候选缓存':'Steam candidate cache',
    '非 Steam / 未识别缓存（仅可导出）':'Non-Steam / unidentified cache (export only)',
    '找到的普通存档（不修改）':'Ordinary save folders (read-only)', '未找到普通存档目录。':'No ordinary save folders found.',
    '待写入':'Planned', '已记录':'Recorded', '未映射':'Unmapped', '未记录':'Missing',
    '手动导入 Steam schema':'Imported Steam schema', '没有成就定义':'No achievement definitions',
    '导入失败':'Import failed', 'AppID 不匹配':'AppID mismatch', '非法 Ubisoft 成就 ID':'Invalid Ubisoft achievement ID',
    '映射已加载，请核对 ID 再建立计划。':'Mapping loaded. Verify IDs before making a plan.',
    'Steam 公共接口没有返回成就；保留现有目录，请通过官方成就页核实。':'No achievements returned; existing catalog retained. Check the official page.',
    'Steam 公共 API + 已有中文 metadata':'Steam public API + available local metadata',
    '缺少缓存':'Missing cache', '先读取可验证的 .spool 文件。':'Load a valid .spool file first.',
    '间隔必须为 0–86400 秒':'Interval must be 0–86400 seconds', '请选择至少一项成就':'Select at least one achievement',
    '选择中含未映射成就或纯本地记录':'Selection contains unmapped or local-only entries',
    '选择中包含已有记录，请取消选择或启用重写选项':'Selection contains existing records. Deselect them or enable replacement.',
    '批量时间超过当前时间':'Planned timestamps extend into the future', '计划无效':'Invalid plan',
    '计划已清空，未修改文件。':'Plan cleared; no files changed.', '缺少计划':'No plan',
    '先加载游戏与缓存，再选择成就并加入计划。':'Load a game and cache, then select achievements and make a plan.',
    '映射未确认':'Mapping not verified',
    'Steam 内部名的数字后缀只是候选 ID。请与 Ubisoft 成就编号核对后勾选确认。':'A Steam numeric suffix is only a candidate ID. Verify it against Ubisoft IDs first.',
    '不允许写入':'Apply unavailable',
    '只有选定游戏的 Steam 候选缓存可以直接写入。其它文件仅可导出副本。':'Direct apply requires the selected game’s Steam candidate cache. Other files are export-only.',
    '原文件已改变；请重新加载，避免覆盖客户端更新。':'Source changed. Reload to avoid overwriting client updates.',
    '确认操作':'Confirm operation', '完成':'Done', '操作失败':'Operation failed',
    '时间超出缓存范围':'Timestamp outside cache range', '不能使用未来时间':'Future timestamps are not supported',
    '计划包含已记录的成就；默认禁止覆盖':'Existing records may not be overwritten by default',
    '变长整数被截断':'Truncated variable-length integer', '无效变长整数':'Invalid variable-length integer',
    '缓存超过大小限制':'Cache exceeds size limit', '记录长度超出文件边界':'Record exceeds file boundary',
    '编号长度超出记录边界':'Achievement ID exceeds record boundary', '编号记录含未知字段':'Unknown ID record field',
    '成就记录含未知字段':'Unknown achievement record field', '记录不符合已验证的规范编码':'Unexpected record encoding',
    '写入结果未通过回读检查':'Generated cache did not pass read-back test', '导出文件校验失败':'Export verification failed',
    '源缓存已改变；重新扫描并预览后再试':'Cache has changed; rescan and preview first',
    '同步进程同时修改了缓存；已取消':'Concurrent cache modification detected; cancelled',
    '替换后验证不一致，可能被客户端重新写入':'Read-back mismatch; the client may have rewritten the cache',
}

def L(text: str) -> str:
    return STRINGS.get(text, text) if LANG == 'en' else text
