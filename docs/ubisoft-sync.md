# Experimental Ubisoft Connect synchronization / 实验性 Ubisoft 同步

Scope: Steam Assassin's Creed Valhalla (AppID 2208920, Ubisoft ID 7013). This is **not** a tested server-side unlock or a guaranteed solution. It uses the locally installed signed Ubisoft Connect SDK in a separate worker, with no credential or ticket collection, no DRM circumvention, no game executable replacement, no new spool entries and no direct protected Steam achievement writes. Closing the session may cause the client to synchronize existing local cache changes. The client/server may reject or overwrite them. Platform rules may apply. The tool cannot reverse a completed server upload.

## How to test / 如何测试

1. Open Ubisoft Connect normally, online, and sign into the account that owns Valhalla on Steam. Verify the linked Steam account. Close all Ubisoft games; do not run other achievement tools during the test. / 正常登录 Ubisoft Connect，确认在线、账号拥有 Steam 版英灵殿且已绑定正确 Steam 账号，退出所有育碧游戏。
2. In Workbench, pick Valhalla and select the detected `7013.spool` under the account cache. Check the local record IDs. / 选择英灵殿与自动发现的缓存，检查本地成就记录 93、94。
3. Click **Sync diagnostics**, then **Attempt Ubisoft sync**. Confirm the account and ownership. The tool backs up the current spool to `exports/ubi-sync-*/original.spool.bak`. / 点击“同步诊断”，再点击“尝试 Ubisoft 服务器同步”，确认账号及所有权，工具会备份现有缓存。
4. The SDK worker reports startup, connectivity, account match and quit status. Startup 0 or 2 and quit 1 are the conventions observed upstream, not an official server acknowledgement. Account matching can only be checked after startup. All pending records may be submitted. / 等待日志；启动、在线、账号匹配、退出四项均通过也只是 SDK 会话成功，不等于服务器成功。
5. Wait for Ubisoft Connect to finish any synchronization, check the official Ubisoft game page, then click **Check my Steam achievements**. Compare online results; only online unlocked status confirms the Steam goal. Do not repeatedly retry if the session fails. / 等待客户端同步，分别核对 Ubisoft 与 Steam 官方在线成就；不要连续重试失败会话。

## Research attribution

The public MIT-licensed [UbiSlot](https://github.com/BalTor02/UbiSlot) source documents the existing installed SDK session approach; references: `Ubisoft/UbisoftConnectSdk.cs`, `Ubisoft/UbisoftGameLauncher.cs`, `Games/UplayGames.txt`, and its README. Reviewed tree `dfc9f62ac034521dd411db5cf6134b5c8fe579de`. This project independently implements a narrow, opt-in SDK session experiment rather than bundling UbiSlot or its ownership APIs. No live account session or server sync was tested during development.
