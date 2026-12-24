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
