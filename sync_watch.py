"""Read-only local cache observation. No account or path in reports."""
import hashlib
import time
import json
import queue
import threading
from pathlib import Path
import webbrowser
from i18n import tr, game_name


def snapshot(path, parser):
    try:
        before = path.stat()
        with path.open('rb') as stream:
            data = stream.read(2000001)
        after = path.stat()
        if (before.st_mtime_ns, before.st_size, before.st_ino) != (after.st_mtime_ns, after.st_size, after.st_ino):
            return 'busy', None, None
        if len(data)>2000000 or not data:
            return 'invalid', None, None
        records = tuple(sorted((r.id,r.timestamp) for r in parser(data)))
        return 'ok', (after.st_mtime_ns, hashlib.sha256(data).digest()), records
    except FileNotFoundError:
        return 'missing', None, None
    except OSError:
        return 'busy', None, None
    except ValueError:
        return 'invalid', None, None


def changes(old,new):
    a,b = set(old),set(new)
    left,right = {k for k,_ in a},{k for k,_ in b}
    return sorted(right-left),sorted(left-right),sorted({k for k,_ in a^b} & left & right)


def monitor(root, game, path, parser):
    import tkinter as tk
    from tkinter import ttk, messagebox
    if not game or not path:
        messagebox.showinfo('Ubisoft',tr('请先选择游戏和对应的缓存。','Select a game and its cache first.'))
        return
    # One diagnostic window at a time; avoid overlapping session workers.
    existing=getattr(root,"_sync_diagnostics",None)
    if existing is not None and existing.winfo_exists():
        existing.lift();return
    win=tk.Toplevel(root)
    root._sync_diagnostics=win
    win.title(tr('同步诊断','Sync diagnostics'))
    box=ttk.Frame(win,padding=16)
    box.pack(fill='both',expand=True)
    ttk.Label(box,text=game_name(game)+'  ·  '+path.name).pack(anchor='w')
    ttk.Label(box,text=tr('保持窗口打开，正常使用 Ubisoft Connect。文件变化无法证明上传成功，请另行核对线上成就。','Keep this open while using Ubisoft Connect. File changes alone cannot confirm uploads. Verify online separately.'),wraplength=680).pack(anchor='w',pady=8)
    status=tk.StringVar()
    ttk.Label(box,textvariable=status).pack(anchor='w')
    log=tk.Text(box,width=82,height=15,wrap='word',state='disabled')
    log.pack(fill='both',expand=True,pady=8)
    previous=valid=None
    running=False
    results=queue.Queue()
    timer=None
    def emit(msg):
        log.configure(state='normal')
        log.insert('end',time.strftime('%H:%M:%S  ')+msg+'\n')
        log.see('end')
        log.configure(state='disabled')
    def tick():
        nonlocal previous,valid,timer
        snap=snapshot(path,parser)
        kind,signature,rows=snap
        status.set(tr('最近检查 ','Last checked ')+time.strftime('%H:%M:%S')+'  ·  '+tr('每 2 秒检查一次','Every 2 seconds'))
        if snap!=previous:
            if kind!='ok':
                emit({'missing':tr('文件不存在','File absent'),'busy':tr('正在变化或无法读取','Changing or unreadable'),'invalid':tr('文件为空、过大或格式异常','Empty, oversized or invalid')}[kind])
            else:
                ids={k for k,_ in rows}
                msg=tr(f'可读，共 {len(rows)} 条',f'Readable, {len(rows)} records')
                if game.appid==2208920:
                    msg+=' | '+tr('本地编号','Local IDs')+' '+', '.join(f'{i} '+('✓' if i in ids else '–') for i in (93,94))
                if valid:
                    add,remove,changed=changes(valid[2],rows)
                    if valid[1][1]==signature[1]:
                        msg+=tr(' | 内容相同',' | Identical content')
                    else:
                        msg+=tr(f' | 新增 {add} 移除 {remove} 时间变化 {changed}',f' | Added {add} removed {remove} time changes {changed}')
                valid=snap
                emit(msg)
            previous=snap
        timer=win.after(2000,tick)
    def close():
        if running:
            messagebox.showinfo('Ubisoft',tr('会话正在运行，请等待结果。','Session is running. Please wait for its report.'),parent=win)
            return
        if timer: win.after_cancel(timer)
        win.destroy()
    def copy():
        win.clipboard_clear()
        win.clipboard_append(f'AppID {game.appid}\n'+log.get('1.0','end-1c'))
    def launch_sync():
        nonlocal running
        from ac_workbench import roots, OUTPUT
        import ubi_sync
        if running:
            return
        try:
            _,_,spool_roots=roots()
            ubi_sync.cache_account(path,spool_roots)
            before=path.read_bytes()
            if not parser(before):
                raise ValueError('Empty cache')
        except (OSError,ValueError) as exc:
            messagebox.showerror('Ubisoft',str(exc),parent=win)
            return
        if not messagebox.askyesno(tr('实验性服务器同步','Experimental server sync'),tr('仅适用于正版 Steam 英灵殿。确认 Ubisoft Connect 在线、登录的是这份缓存对应的账号、拥有该游戏，且未运行任何 Ubisoft 游戏。启动与退出 SDK 会话可能上传全部待同步缓存，不能撤回。账户匹配只能在会话启动后检查；成功退出也不代表服务器已接受。继续？','For legitimately owned Steam Valhalla only. Confirm Ubisoft Connect is online, signed into the account for this cache, owns the game, and no Ubisoft game is running. Opening and closing the SDK session may upload all pending records, irreversibly. Account matching happens after startup; even a successful exit is not server confirmation. Continue?'),parent=win):
            return
        try:
            import tempfile
            OUTPUT.mkdir(parents=True,exist_ok=True)
            backup=Path(tempfile.mkdtemp(prefix='ubi-sync-',dir=OUTPUT))/'original.spool.bak'
            backup.write_bytes(before)
            if path.read_bytes()!=before:
                raise ValueError('Cache changed; retry after checking the client.')
        except (OSError,ValueError) as exc:
            messagebox.showerror('Ubisoft',str(exc),parent=win)
            return
        running=True
        trigger.configure(state='disabled')
        emit(tr('已备份本地缓存，正在尝试启动并结束 SDK 会话……','Local backup saved. Attempting SDK startup and shutdown…'))
        def job():
            try: results.put(ubi_sync.run_session(path))
            except Exception as exc: results.put({'error':str(exc),'server_confirmed':False})
        threading.Thread(target=job,daemon=True).start()
        def poll():
            nonlocal running
            try: report=results.get_nowait()
            except queue.Empty:
                win.after(250,poll);return
            running=False
            trigger.configure(state='normal')
            emit(json.dumps(report,ensure_ascii=False))
            if report.get('startup') in (0,2) and report.get('connected') and report.get('account_match') and report.get('quit')==1:
                emit(tr('SDK 会话成功结束；请等待客户端同步并核对 Steam 在线成就。服务器同步仍未确认。','SDK session completed. Wait for the client and verify online Steam achievements. Server synchronization remains unconfirmed.'))
            else:
                emit(tr('没有确认完整 SDK 会话，请检查 Ubisoft 客户端状态，不要连续重试。','Full SDK session not confirmed. Check Ubisoft Connect before retrying.'))
        win.after(250,poll)
    if game.appid==2208920:
        trigger=ttk.Button(box,text=tr('尝试 Ubisoft 服务器同步','Attempt Ubisoft sync'),command=launch_sync)
        trigger.pack(anchor='w',pady=(0,8))
    ttk.Button(box,text=tr('复制诊断记录','Copy report'),command=copy).pack(side='left')
    ttk.Button(box,text=tr('核对个人 Steam 成就','Check my Steam achievements'),command=lambda:webbrowser.open(f'https://steamcommunity.com/my/achievements/{game.appid}/')).pack(side='left',padx=6)
    ttk.Button(box,text=tr('停止并关闭','Stop and close'),command=close).pack(side='right')
    win.protocol('WM_DELETE_WINDOW',close)
    tick()
