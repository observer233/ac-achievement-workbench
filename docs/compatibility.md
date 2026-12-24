# Compatibility / 适配矩阵

Snapshot: 2026-12-23. These are public Steam achievement definitions, **not** online unlock-test results. Ubisoft IDs are candidates and can differ by region and distribution channel.

| Steam title | AppID | Public IDs | Ubisoft Steam candidate game IDs | Definition evidence |
|---|---:|---:|---|---|
| Director's Cut | 15100 | — | — | No Steam achievements identified |
| II | 33230 | — | 4919 | No Steam achievements identified |
| Brotherhood | 48190 | — | — | No Steam achievements identified |
| Revelations | 201870 | 48 | 59 | Steam schema |
| III original | 208480 | 44 | 54 | Steam public API |
| Liberation HD | 260210 | 30 | 632 | Steam public API |
| Black Flag | 242050 | 60 | 437 | Steam schema |
| Freedom Cry | 277590 | 12 | 665 | Steam public API |
| Unity | 289650 | 57 | 857, 945 | Steam public API |
| Rogue | 311560 | 46 | 934, 1187, 1662 | Steam public API |
| Syndicate | 368500 | 56 | 1957, 1958 | Steam public API |
| Chronicles: China | 354380 | 18 | 1841 | Steam public API |
| Chronicles: India | 359610 | 18 | 1849 | Steam public API |
| Chronicles: Russia | 359600 | 17 | 1850 | Steam public API |
| Origins | 582160 | 67 | 4923 | Steam public API |
| Odyssey | 812140 | 93 | 5092 | Steam public API |
| III Remastered | 911400 | 84 | 5184 | Steam public API |
| Valhalla | 2208920 | 94 | 7013 | Steam schema |
| Mirage | 3035570 | 61 | 6101 | Steam public API |
| Shadows | 3159330 | 75 | 1081 | Steam schema |
| Black Flag Resynced | 3751950 | 49 | 66088 | Steam public API |

Most public Steam internal names resemble `AC…_Ach_57`; Origins and Odyssey return `001`-style numeric names. Their numeric portions are **candidates**, not proven Ubisoft IDs. The original AC III public list skips internal ID 32.

Parsing: validated by synthetic records and read-only local examples. Definition catalog: queried public Steam API and local Steam schema. Each game's server synchronization: unverified. Changing a local record may be rejected or overwritten by either service.


## v0.3.0-beta Steam-mode evidence

The new opt-in Steam-mode dialog is independent of local Ubisoft cache processing. It recognizes local Steam accounts and schema permissions, checks account/AppID/online license using a short separate Steamworks session, and only allows submission when the local Steam definition is explicitly client-writable (permission 0), the live status is locked, and the user confirms. Server-protected and unknown permissions are not bypassed.

**Observed Valhalla schema:** all 94 local definitions protected, including `ACValhalla_Ach_93` and `ACValhalla_Ach_94` (permission 2). This is public definition metadata, not private progress or proof of a live achievement write. Read/write Steamworks worker behavior is covered with offline synthetic fixtures; real online session initialization for uninstalled games, server unlock and Ubisoft headless sync are unverified. See [Steamworks documentation on server permissions](https://partner.steamgames.com/doc/features/achievements#game_server_stats) and [v0.3.0 guide](tutorials/v0.3.0-beta/guide.en.md).
