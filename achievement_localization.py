"""Public achievement display localization. No account, save or unlock data.
Keep translated requirements separate from official titles and candidate IDs.
"""
from __future__ import annotations
import ctypes
import functools
import json
import os
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

DATA = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent)) / 'achievement_translations.json'
HAN = re.compile(r'[\u3400-\u9fff]')


def han(value):
    return bool(HAN.search(value or ''))


def normalize(value):
    return ' '.join(unicodedata.normalize('NFKC',value or '').replace('’',"'").replace('“','"').replace('”','"').replace('…','...').casefold().split())


@functools.lru_cache(maxsize=1)
def translations():
    try:
        return json.loads(DATA.read_text(encoding='utf-8'))
    except (OSError,ValueError):
        return {}


def simplify(text):
    if not text or os.name!='nt':return text
    try:
        fn=ctypes.WinDLL('kernel32.dll').LCMapStringEx
        fn.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_wchar_p,ctypes.c_int,ctypes.c_wchar_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_long]
        fn.restype=ctypes.c_int
        flags=0x02000000 # LCMAP_SIMPLIFIED_CHINESE
        size=fn('zh-CN',flags,text,len(text),None,0,None,None,0)
        if size<=0:return text
        buf=ctypes.create_unicode_buffer(size+1)
        if fn('zh-CN',flags,text,len(text),buf,size,None,None,0):return buf.value
    except (OSError,ValueError,AttributeError):pass
    return text


def translated_requirement(appid,api,title_en,desc_en):
    data=translations(); key=str(appid)
    fixed=data.get('api',{}).get(key,{}).get(api)
    if fixed:return fixed
    for title,value in data.get('requirements',{}).get(key,{}).items():
        if normalize(title)==normalize(title_en):
            return value
    # Only translate known complete patterns, never guess from API sequence numbers.
    m=re.fullmatch(r'Complete (?:DNA |Memory )?Sequence (\d+)\.?',desc_en or '',re.I)
    if m:return f'完成记忆序列 {int(m.group(1))}。'
    m=re.fullmatch(r'Complete (?:DNA |Memory )?Sequence (\d+) in under (\d+) minutes?\.?',desc_en or '',re.I)
    if m:return f'在 {m.group(2)} 分钟内完成记忆序列 {m.group(1)}。'
    return ''


def fields(appid,api,name_en='',name_zh='',name_tw='',desc_en='',desc_zh='',desc_tw=''):
    # Steam may silently return English when a requested language is unavailable.
    name_en=name_en or api
    official_title=name_zh if han(name_zh) else name_tw if han(name_tw) else ''
    if han(desc_zh):zh=desc_zh;source='official-zh'
    elif han(desc_tw):zh=simplify(desc_tw);source='official-tw'
    else:
        zh=translated_requirement(appid,api,name_en,desc_en);source='community-zh' if zh else ''
    return {'title_en':name_en,'title_zh':official_title,'description_en':desc_en,
            'description_zh':zh,'description_source':source}


def display(row,lang='zh'):
    result=dict(row)
    if lang=='en':
        result['title']=row.get('title_en') or row.get('title') or row['api']
        result['description']=row.get('description_en') or ('Requirement unavailable.' if not row.get('description') else row['description'])
    else:
        result['title']=row.get('title_zh') or row.get('title_en') or row.get('title') or row['api']
        if row.get('description_zh'):
            result['description']=row['description_zh']
        elif row.get('description_en'):
            result['description']='暂无可靠中文翻译。原文：'+row['description_en']
        else:
            result['description']='尚未获取成就要求，请在线刷新 Steam 列表。'
    return result


def from_schema(appid,api,name,desc):
    def val(obj,lang):
        return str(obj.get(lang) or '') if isinstance(obj,dict) else str(obj or '') if lang=='english' else ''
    return fields(appid,api,val(name,'english'),val(name,'schinese'),val(name,'tchinese'),
                  val(desc,'english'),val(desc,'schinese'),val(desc,'tchinese'))


def merge_display(row,metadata,lang):
    # Use read-only public metadata without touching status, timestamp or mapping.
    result=dict(row)
    if metadata:
        for key in ('title_en','title_zh','description_en','description_zh','description_source'):
            if metadata.get(key):result[key]=metadata[key]
    return display(result,lang)


def fetch_metadata(appid,lang):
    """Explicit user-triggered public request to Steam only; includes hidden definitions."""
    if type(appid) is not int or appid<=0 or lang not in ('english','schinese','tchinese'):
        raise ValueError('Invalid Steam catalog request')
    url=f'https://api.steampowered.com/IPlayerService/GetGameAchievements/v1/?appid={appid}&language={lang}'
    req=urllib.request.Request(url,headers={'User-Agent':'AC-Achievement-Workbench/0.3.1'})
    with urllib.request.urlopen(req,timeout=20) as response:
        raw=response.read(5_000_001)
    if len(raw)>5_000_000:raise ValueError('Steam catalog too large')
    rows=json.loads(raw).get('response',{}).get('achievements',[])
    return {r['internal_name']:r for r in rows if isinstance(r,dict) and isinstance(r.get('internal_name'),str)}


def public_fields(appid,fetch=fetch_metadata):
    en=fetch(appid,'english');zh=fetch(appid,'schinese')
    if not en:return []
    # Traditional text is needed only when Steam falls back to English in simplified Chinese.
    need_tw=any(not han(zh.get(api,{}).get('localized_desc','')) or not han(zh.get(api,{}).get('localized_name','')) for api in en)
    tw={}
    if need_tw:
        try:tw=fetch(appid,'tchinese')
        except (OSError,ValueError):pass
    rows=[]
    for api,e in en.items():
        z=zh.get(api,{});t=tw.get(api,{})
        rows.append(dict(api=api,**fields(appid,api,e.get('localized_name',''),z.get('localized_name',''),t.get('localized_name',''),
                            e.get('localized_desc',''),z.get('localized_desc',''),t.get('localized_desc',''))))
    return rows
