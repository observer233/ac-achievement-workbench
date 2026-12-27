"""Bilingual Steam session / sync diagnostics UI."""
from __future__ import annotations

import datetime as dt
from pathlib import Path
import queue
import threading
import webbrowser

import steam_bridge as bridge
import achievement_localization as localization
from i18n import tr, game_name


def open_steam_mode(parent, game, steam_roots, local_rows, cache_count, parse_binary, smoke=False):
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    win=tk.Toplevel(parent)
    if smoke: win.withdraw()
    win.title(tr("免安装 Steam 模式","Steam mode — no game installation"))
    win.geometry("1060x710")
    win.minsize(880,620)
    win.transient(parent)
    if not smoke: win.grab_set()
    content=ttk.Frame(win,padding=16);content.pack(fill="both",expand=True)
    ttk.Label(content,text=game_name(game),style="Title.TLabel").pack(anchor="w")
    ttk.Label(content,text=tr(
        "Steam 会话可尝试在游戏未安装时读取成就；不代表 Ubisoft 已启动或同步。",
        "A Steam session can attempt to read achievements without installing the game; it does not start or sync Ubisoft Connect."),
        wraplength=940).pack(anchor="w",pady=(3,10))

    installed=bridge.installed(game.appid,steam_roots)
    permissions=bridge.local_permissions(game.appid,steam_roots,parse_binary)
    account_ids=sorted({r["steamid"] for p in steam_roots for r in bridge.login_accounts(Path(p))})
    hint,source=bridge.suggested_account(steam_roots)
    display_account={str(i):i for i in account_ids}
    account=tk.StringVar(value=str(hint) if hint else "")
    runtime=tk.StringVar(value=tr("正在查找 Valve 签名运行库…","Looking for a Valve-signed Steamworks runtime…"))
    session_status=tk.StringVar(value=tr("尚未连接 Steam；下方仅为本地成就定义。","Steam not connected; the table initially shows local definitions only."))
    search=tk.StringVar()
    missing=tk.BooleanVar(value=False)
    catalog_metadata={r["api"]:r for r in local_rows if not r["api"].startswith("local:")}
    rows=[dict(r,unlocked=None,timestamp=None) for r in catalog_metadata.values()]
    state={"sdk":None,"busy":False,"live":False,"account":None,"rows":rows,"permissions":permissions}
    events=queue.Queue()

    metadata=ttk.Frame(content,style="Card.TFrame",padding=10);metadata.pack(fill="x",pady=(0,8))
    install_label=tr("已安装（可正常启动）","Installed (normal launch available)") if installed else tr("未安装（仍可尝试 Steam 会话）","Not installed (Steam session can be attempted)")
    ttk.Label(metadata,text=f"AppID {game.appid}   |   {install_label}   |   "+
              tr(f"本地 Ubisoft 缓存：{cache_count} 个",f"Local Ubisoft cache files: {cache_count}"),style="Card.TLabel").pack(anchor="w")
    row=ttk.Frame(metadata,style="Card.TFrame");row.pack(fill="x",pady=(8,3))
    ttk.Label(row,text=tr("Steam 登录账号（SteamID64）","Steam account (SteamID64)"),style="Card.TLabel").pack(side="left")
    accountbox=ttk.Combobox(row,textvariable=account,values=list(display_account),state="readonly",width=26)
    accountbox.pack(side="left",padx=8)
    ttk.Label(row,text=tr("仅本机识别，连接时核对实际账号和游戏所有权。","Detected locally; actual identity and license checked in the session."),style="Muted.TLabel").pack(side="left")
    row=ttk.Frame(metadata,style="Card.TFrame");row.pack(fill="x",pady=(6,0))
    ttk.Label(row,textvariable=runtime,style="Muted.TLabel",wraplength=760).pack(side="left",fill="x",expand=True)
    ttk.Button(row,text=tr("手动选择运行库","Choose runtime"),command=lambda:select_runtime()).pack(side="right")
    actions=ttk.Frame(content);actions.pack(fill="x",pady=(0,6))
    read_btn=ttk.Button(actions,text=tr("读取 Steam 实际成就","Read Steam achievements"),style="Accent.TButton",command=lambda:read_live())
    read_btn.pack(side="left")
    ttk.Button(actions,text=tr("打开 Steam 成就页","Open Steam achievement page"),command=lambda:open_profile()).pack(side="left",padx=6)
    launch=ttk.Button(actions,text=tr("通过 Steam 正常启动","Launch game normally"),command=lambda:launch_game())
    launch.pack(side="left")
    if not installed: launch.state(["disabled"])
    ttk.Entry(actions,textvariable=search,width=24).pack(side="right")
    ttk.Checkbutton(actions,text=tr("仅未解锁","Locked only"),variable=missing,command=lambda:render()).pack(side="right",padx=5)
    treeframe=ttk.Frame(content);treeframe.pack(fill="both",expand=True)
    table=ttk.Treeview(treeframe,columns=("api","title","permission","state","time"),show="headings",selectmode="extended")
    for col,label,width in [("api",tr("Steam 内部编号","Steam API name"),190),("title",tr("成就名称","Achievement"),250),
        ("permission",tr("写入权限","Permission"),145),("state",tr("Steam 状态","Steam status"),120),("time",tr("线上时间","Reported time"),165)]:
        table.heading(col,text=label);table.column(col,width=width,minwidth=85)
    scrollbar=ttk.Scrollbar(treeframe,orient="vertical",command=table.yview);table.configure(yscrollcommand=scrollbar.set)
    table.pack(side="left",fill="both",expand=True);scrollbar.pack(side="right",fill="y")
    table.tag_configure("protected",foreground="#a15c12")
    table.tag_configure("unlocked",foreground="#17674d")
    detail=tk.StringVar(value=tr("选择一行查看操作条件。","Select a row to inspect the conditions."))
    ttk.Label(content,textvariable=detail,wraplength=970).pack(anchor="w",pady=(8,5))
    footer=ttk.Frame(content);footer.pack(fill="x")
    apply_btn=ttk.Button(footer,text=tr("提交选中的客户端可写成就","Submit selected client-writable achievements"),
        command=lambda:apply_selected());apply_btn.pack(side="right")
    ttk.Label(footer,text=tr("不绕过服务器权限；不能指定 Steam 历史时间。","No server permission bypass or historical Steam timestamp."),wraplength=650).pack(side="left")
    ttk.Label(content,textvariable=session_status,wraplength=970,foreground="#415c71").pack(anchor="w",pady=(8,0))
    iid_to_row={}

    def render():
        table.delete(*table.get_children());iid_to_row.clear()
        q=search.get().strip().lower()
        for i,r in enumerate(state["rows"]):
            if q and q not in (r["api"]+" "+r["title"]+" "+r.get("description", "")).lower():continue
            if missing.get() and r["unlocked"] is not False:continue
            value=state["permissions"].get(r["api"]);kind=bridge.permission_label(value)
            p=tr("客户端可写","Client-writable") if kind=="client" else tr("服务器保护","Server-protected") if kind=="protected" else tr("未知，不写入","Unknown — blocked")
            if value is not None: p+=f" ({value})"
            s=tr("已解锁","Unlocked") if r["unlocked"] is True else tr("未解锁","Locked") if r["unlocked"] is False else tr("未读取","Not read")
            t=dt.datetime.fromtimestamp(r["timestamp"]).strftime("%Y-%m-%d %H:%M:%S") if r.get("timestamp") else "—"
            iid=str(i);iid_to_row[iid]=r
            table.insert("","end",iid=iid,values=(r["api"],r["title"],p,s,t),tags=("protected",) if kind=="protected" else ("unlocked",) if r["unlocked"] is True else ())
        buttons()

    def buttons():
        accountbox.configure(state="disabled" if state["busy"] else "readonly")
        ready=not state["busy"] and state["sdk"] is not None and account.get() in display_account
        read_btn.state(["!disabled"] if ready else ["disabled"])
        ok=ready and state["live"] and state["account"]==display_account.get(account.get())
        selected=[iid_to_row[i] for i in table.selection() if i in iid_to_row]
        ok=ok and bool(selected) and len(selected)<=bridge.MAX_SELECTED and all(
            r["unlocked"] is False and state["permissions"].get(r["api"])==0 for r in selected)
        apply_btn.state(["!disabled"] if ok else ["disabled"])

    def update_detail(_=None):
        selected=[iid_to_row[i] for i in table.selection() if i in iid_to_row]
        if selected:
            r=selected[0];permission=state["permissions"].get(r["api"])
            requirement=tr("成就要求：","Requirement: ")+(r.get("description") or tr("暂无要求","Unavailable"))
            if permission is not None and permission!=0:
                detail.set(requirement+"\n"+tr(f"{r['api']}：Steam 定义限制客户端写入（权限 {permission}）。仅靠模拟 Steam 启动无法解锁；需要官方游戏/服务处理。",
                    f"{r['api']}: Steam restricts client writes (permission {permission}). A Steam session alone cannot unlock it; the official game/service must handle it."))
            elif permission is None: detail.set(requirement+"\n"+tr("本地没有该成就的可靠权限定义；禁止写入。","No reliable local permission definition; writes blocked."))
            else:detail.set(requirement)
        else:detail.set(tr("选择一行查看操作条件。","Select a row to inspect the conditions."))
        buttons()

    def account_changed(_=None):
        state.update(live=False,account=None)
        state["rows"]=[dict(r,unlocked=None,timestamp=None) for r in state["rows"]]
        session_status.set(tr("账号选择已改变，请重新读取。","Account selection changed; read again."))
        render()

    def start_job(kind,fn):
        if state["busy"]:return
        state["busy"]=True;buttons()
        def worker():
            try:events.put((kind,fn(),None))
            except Exception as exc:events.put((kind,None,str(exc)))
        threading.Thread(target=worker,daemon=True).start()

    def select_runtime():
        if state["busy"]:return
        file=filedialog.askopenfilename(parent=win,filetypes=[("Steamworks SDK","steam_api64.dll")])
        if not file:return
        p=Path(file)
        runtime.set(tr("正在验证运行库签名…","Verifying runtime signature…"))
        start_job("runtime",lambda:p if bridge.looks_like_sdk(p) and bridge.valve_signed(p) else None)

    def read_live():
        if not state["sdk"] or account.get() not in display_account:return
        if not messagebox.askyesno(tr("连接 Steam","Connect to Steam"),tr(
           "将建立一个短暂的 Steamworks 会话并读取成就、账号与许可证。Steam 可能暂时显示正在游玩并记录少量时长。不会写入成就或启动 Ubisoft；继续？",
           "Open a short Steamworks session to read achievements, account and license? Steam may briefly display the game as running and record playtime. No achievement write or Ubisoft launch."),
           parent=win):return
        selected_id=display_account[account.get()];sdk=state["sdk"]
        session_status.set(tr("正在建立 Steam 会话并读取…","Opening a Steam session and reading…"))
        start_job("read",lambda:bridge.run_session(game.appid,selected_id,sdk))

    def apply_selected():
        if not state["live"] or state["account"]!=display_account.get(account.get()):return
        try:
            targets=bridge.choose_targets(state["rows"],[iid_to_row[i]["api"] for i in table.selection()],state["permissions"])
        except ValueError as exc:
            messagebox.showwarning(tr("未执行写入","No write performed"),str(exc),parent=win);return
        if not messagebox.askyesno(tr("确认 Steam 写入","Confirm Steam write"),tr(
            f"向当前 Steam 账号提交 {len(targets)} 项客户端可写成就？\n"+ "\n".join(targets)+
            "\n这会改变账号线上状态，可能违反平台规则；时间由 Steam 决定，不能保证撤销，也不激活 Ubisoft 成就。",
            f"Submit {len(targets)} client-writable achievements to the active Steam account?\n"+"\n".join(targets)+
            "\nThis changes online account state and may violate platform rules. Steam controls the timestamp; no guaranteed undo or Ubisoft unlock."),
            parent=win):return
        sdk=state["sdk"];selected_id=state["account"]
        session_status.set(tr("等待 Steam 提交回执及重新读取…","Waiting for Steam store result and fresh read…"))
        def submit():
            result=bridge.run_session(game.appid,selected_id,sdk,"apply",targets)
            if not result.get("ok"):return result
            verification=bridge.run_session(game.appid,selected_id,sdk,"read")
            result["verification"]=verification
            return result
        start_job("apply",submit)

    def show_failure(reason):
        reason=str(reason)
        hint=tr("请保留下面的完整错误信息。","Keep the full error below.")
        for key,zh,en in [
            ("user changed","所选 SteamID 与实际登录账号不一致。请重新选择当前账号。","Select the currently signed-in SteamID."),
            ("initialization","请确认 Steam 在线、工具与 Steam 使用相同 Windows 用户和权限。若仍失败，未安装游戏的会话可能不可用。","Check Steam online status and matching Windows privileges. Uninstalled sessions may be unavailable."),
            ("license","请检查当前账号是否拥有该 Steam 版本。","Check the Steam license for this edition."),
            ("runtime","请重新选择本机签名有效的兼容运行库。","Choose a compatible signed local runtime."),
            ("stats","未收到有效成就数据。请先打开 Steam 个人成就页核实。","Check the Steam achievement page before retrying."),
            ("offline","请先登录 Steam 并切换至在线模式。","Sign in and switch Steam to online mode.")]:
            if key in reason.lower():
                hint=tr(zh,en)
                break
        session_status.set(hint)
        messagebox.showerror(tr("Steam 会话失败","Steam session failed"),hint+"\n\n"+reason,parent=win)

    def use_result(result):
        if not result.get("ok"):
            state.update(live=False,account=None)
            state["rows"]=[dict(r,unlocked=None,timestamp=None) for r in state["rows"]]
            show_failure(result.get("error","Unknown error"))
            render();return False
        if result.get("steamid")!=display_account.get(account.get()) or result.get("appid")!=game.appid:
            state.update(live=False,account=None);session_status.set(tr("账号或游戏已改变，请重新读取。","Account or game changed; read again."));render();return False
        rows=[]
        for row in result["rows"]:
            source=catalog_metadata.get(row["api"],{})
            title=row.get("title",row["api"]);desc=row.get("description","")
            fallback=localization.fields(game.appid,row["api"],title,title if localization.han(title) else '', '',desc,desc if localization.han(desc) else '')
            rows.append(localization.merge_display(dict(row,**fallback),source,tr('zh','en')))
        state.update(rows=rows,permissions=result["permissions"],live=True,account=result["steamid"])
        render();return True

    def poll():
        try:
            kind,result,error=events.get_nowait()
        except queue.Empty:
            if win.winfo_exists():win.after(100,poll)
            return
        state["busy"]=False
        if error:
            show_failure(error)
        elif kind=="runtime":
            state["sdk"]=result
            runtime.set(tr("已找到 Valve 签名 Steamworks 运行库（不分发 DLL）。","Valve-signed Steamworks runtime found (DLL is not distributed).") if result else
                        tr("未找到兼容且有效签名的 steam_api64.dll；可手动选择。","No compatible signed steam_api64.dll; choose one manually."))
        elif kind=="read":
            if use_result(result):
                complete=sum(r["unlocked"] is True for r in state["rows"])
                known=sum(r["unlocked"] is not None for r in state["rows"])
                session_status.set(tr(f"已核对账号和许可证；Steam 读取 {known}/{len(state['rows'])} 项状态，{complete} 项已解锁。未触发 Ubisoft 同步。",
                    f"Account and license checked; Steam returned {known}/{len(state['rows'])} statuses, {complete} unlocked. Ubisoft synchronization not triggered."))
        elif kind=="apply":
            if not result.get("ok"):
                use_result(result)
            else:
                w=result.get("write") or {}
                v=result.get("verification") or {}
                fresh=use_result(v)
                confirmed=set(r["api"] for r in state["rows"] if r["unlocked"] is True) if fresh else set()
                count=len(set(w.get("accepted",[])) & confirmed)
                if w.get("store_result")==1 and count==len(w.get("accepted",[])) and count>0:
                    session_status.set(tr(f"Steam 提交回执成功，重新读取确认 {count} 项；拒绝 {len(w.get('rejected',[]))} 项。请在 Steam 个人成就页复核；Ubisoft 未验证。",
                        f"Steam store callback succeeded and fresh read confirms {count}; rejected {len(w.get('rejected',[]))}. Check your Steam profile; Ubisoft unverified."))
                else:
                    session_status.set(tr("提交回执或重新读取未确认成功；不要重复提交，先检查 Steam 成就页。",
                        "Store acknowledgment or fresh read did not confirm success. Do not retry blindly; inspect the Steam achievement page."))
        buttons()
        if win.winfo_exists():win.after(100,poll)

    def open_profile():
        steamid=display_account.get(account.get())
        url=f"https://steamcommunity.com/profiles/{steamid}/stats/{game.appid}/achievements/" if steamid else f"https://steamcommunity.com/stats/{game.appid}/achievements/"
        webbrowser.open(url)

    def launch_game():
        if installed and messagebox.askyesno(tr("正常启动","Normal launch"),tr("这会通过 Steam 启动真实游戏，不是模拟会话。继续？","This starts the real game through Steam, not a simulated session. Continue?"),parent=win):
            webbrowser.open(f"steam://rungameid/{game.appid}")

    def close():
        if state["busy"]:
            messagebox.showinfo(tr("操作进行中","Operation in progress"),tr("请等待当前 Steam 操作返回。","Please wait for the current Steam operation."),parent=win);return
        win.destroy()

    win.protocol("WM_DELETE_WINDOW",close)
    accountbox.bind("<<ComboboxSelected>>",account_changed)
    table.bind("<<TreeviewSelect>>",update_detail)
    search.trace_add("write",lambda *_:render())
    if not account_ids:
        session_status.set(tr("未找到 Steam 登录记录。请先登录 Steam，再关闭重开此窗口。","No Steam login records found. Sign in to Steam, then reopen this window."))
    elif source=="ambiguous":
        session_status.set(tr("发现多个本地账号，请先选择正确 SteamID。","Multiple local Steam accounts; choose the correct SteamID."))
    render()
    if not smoke:
        win.after(100,poll)
        start_job("runtime",lambda:bridge.find_runtime(steam_roots))
    return win
