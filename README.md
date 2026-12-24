<p align="center"><img src="docs/brand.svg" alt="AC Achievement Workbench" width="850"></p>

# AC Achievement Workbench

**A local-first desktop workbench for Assassin's Creed achievement caches on Steam / Ubisoft Connect.**

[**Download**](https://github.com/observer233/ac-achievement-workbench/releases) · [Compatibility matrix](docs/compatibility.md) · [Illustrated tutorial](#illustrated-tutorial) · [Report an issue](https://github.com/observer233/ac-achievement-workbench/issues/new/choose)

**Read about the project in your language:**

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](docs/languages/README.zh-TW.md) · [日本語](docs/languages/README.ja.md) · [한국어](docs/languages/README.ko.md) · [Français](docs/languages/README.fr.md)

[Deutsch](docs/languages/README.de.md) · [Español](docs/languages/README.es.md) · [Português (Brasil)](docs/languages/README.pt-BR.md) · [Русский](docs/languages/README.ru.md) · [Italiano](docs/languages/README.it.md) · [Türkçe](docs/languages/README.tr.md)

The translations explain the project and quick start; the current app interface supports English and Simplified Chinese.

AC Achievement Workbench helps inspect local achievement records, compare them with Steam's achievement definitions and prepare explicit timestamp-editing plans. It is designed for researchers, modding enthusiasts and players investigating local achievement-cache issues. It is an independent community project, not affiliated with Valve or Ubisoft.

## New in v0.3.0-beta: Steam mode without game installation

[Complete illustrated Steam-mode guide](docs/tutorials/v0.3.0-beta/guide.en.md) · [Latest release](https://github.com/observer233/ac-achievement-workbench/releases/tag/v0.3.0-beta)

Select an uninstalled title and click **Steam mode (no install)**. The separate dialog detects local SteamID64 records, checks the actual logged-in account and license in an opt-in isolated Steamworks session, reads live status when available and exposes local schema permissions. Only verified locked client-writable entries can be submitted; protected/unknown definitions are blocked. No Valve DLL is redistributed.

**Valhalla:** the inspected schema had 94 protected achievements, including new entries 93 and 94 (permission 2). The experimental mode does not unlock them or emulate Ubisoft Connect. The below v0.2.0 tutorial remains applicable to the local-cache workflow. Real online session and server-side unlock remain unverified.

![Steam mode entry](docs/tutorials/v0.3.0-beta/02-mode.png)

![Valhalla permissions](docs/tutorials/v0.3.0-beta/04-permissions.png)

## Downloads

Choose the format that fits your workflow. Download only from this repository's [Releases](../../releases) and verify the published SHA-256 checksums.

| Package | Recommended for | Requires Python? |
| --- | --- | --- |
| `windows-x64.msi` | Standard per-user Windows installation and uninstall | No |
| `windows-x64.exe` | Standalone executable, no installation | No |
| `windows-x64-portable.zip` | Portable folder with documentation | No |
| `source.zip` | Development, inspection and customization | Yes, Python 3.12 |

**Windows x64 is the supported release platform.** The initial public release is a beta: the program and MSI are unsigned, and server-side synchronization has not been validated across titles. Windows may display a reputation warning. Do not disable security software or ignore an unexpected warning.

## What it can do

- Discover Steam game libraries, Ubisoft Connect cache files, and ordinary save folders (ordinary saves are **read-only**).
- Inspect actual nested, variable-length binary records rather than assuming each record is twelve bytes long.
- Browse 21 Steam releases; 18 titles have bundled public achievement identifiers (929 identifiers in the current catalog).
- Load local Steam schemas for localized names and descriptions; fetch public Steam IDs without account credentials.
- Select single or multiple records, build an explicit timestamp plan, and preview existing versus planned local values.
- Export a separate cache copy, original backup and SHA-256 manifest. Direct local apply is opt-in, with a second confirmation and stale-file checks.
- Switch between English and Simplified Chinese from the application header.

## Quick start

1. Download the Windows x64 EXE from [Releases](https://github.com/observer233/ac-achievement-workbench/releases/tag/v0.3.0-beta) and run it.
2. Launch the target game normally once, exit the clients, scan and select the correct account's achievement cache.
3. Select one achievement and verify its actual Steam-to-Ubisoft ID mapping.
4. Enter the local timestamp and add a plan; use interval 0 for a single entry.
5. Preview and export a separate copy; retain the original backup.
6. Use **Back up & apply to cache** and verify local readback. Local writing is not a Steam unlock.
7. Launch the same game normally, and check the actual Steam achievement status independently.

[Read the full illustrated walkthrough and troubleshooting guide](docs/tutorials/v0.2.0-beta/guide.en.md).

The app does not alter the operating-system clock, inject into game processes, install hooks, request Steam or Ubisoft passwords, or automatically contact either service with local account data.

## Important: local records are not server achievements

Steam and Ubisoft may reject, ignore or overwrite edited local records. The public Steamworks interface exposes achievement status and unlock-time retrieval, but does not expose a general method for setting arbitrary historical server unlock timestamps. No account safety, synchronization, or online unlock result is guaranteed. Editing a local cache may violate platform rules. Use only where you have authorization and understand the consequences. Backups restore local files, not changes already synchronized by a service.

Only candidate mappings with known numeric formats are prefilled, and they require explicit confirmation. See the [compatibility matrix](docs/compatibility.md) for the actual evidence level. Unmapped entries are not silently assigned arbitrary IDs.

## Build and test

```powershell
py -3.12 -m unittest -v test_workbench.py test_steam_bridge.py
py -3.12 ac_workbench.py --lang en
py -3.12 ac_workbench.py --lang zh
```

Build the Windows distributions:

```powershell
py -3.12 -m pip install -r requirements-build.txt
py -3.12 build_release.py
```

The builder produces all four packages and `SHA256SUMS.txt` in `dist/`; it smoke-tests both GUI languages and verifies the MSI database. The normal test suite uses synthetic records. A read-only local scan test is opt-in via `AC_WORKBENCH_TEST_LOCAL=1`. No account data, save files, private Steam/Ubisoft identifiers or publisher-owned artwork are bundled in the public repository. Public identifier snapshots contain only achievement API identifiers, not publisher-localized descriptive assets.

## Sources and acknowledgments

- [Steamworks ISteamUserStats](https://partner.steamgames.com/doc/api/ISteamUserStats)
- [Steam Web API](https://partner.steamgames.com/doc/webapi/ISteamUserStats)
- [Ubisoft documentation for Shadows](https://www.ubisoft.com/en-ca/help/assassins-creed-shadows/gameplay/article/managing-your-saved-games-in-assassins-creed-shadows/000111219) and [Valhalla](https://www.ubisoft.com/en-ca/help/assassins-creed-valhalla/gameplay/article/managing-your-saved-games-in-assassins-creed-valhalla/000079345)
- [Community Ubisoft game-ID list](https://github.com/Haoose/UPLAY_GAME_ID) and [regional mappings](https://github.com/LeePich/Uplay_SaveGames_ID)
- [Original community investigation](https://www.xiaoheihe.cn/app/bbs/link/161770e9504d)

If you discover a mapping discrepancy or an unsupported record format, please file a minimal, synthetic reproduction. Never attach real account identifiers, full saves, authentication data or private file paths.

## License

The workbench's original source code is available under the [MIT License](LICENSE). Assassin's Creed, Steam and Ubisoft are trademarks of their respective owners. Their assets, services and intellectual property are not licensed by this project.

## Illustrated tutorial

**[From download to checking one achievement: full walkthrough](docs/tutorials/v0.2.0-beta/guide.en.md)** (eight steps with illustrations, expected results and troubleshooting).

Version v0.2.0-beta. The diagrams use actual button names and synthetic data, not screenshots of a successful Steam account unlock. Adding a plan and exporting a copy leave the original unchanged; only direct local apply writes the cache. Online status must be verified independently.

### 1. Download and run

![Download the EXE / 下载程序](docs/tutorials/v0.2.0-beta/01-download.png)

### 2. Prepare the game, account and existing cache

![Prepare the game and linked account / 准备游戏及绑定账号](docs/tutorials/v0.2.0-beta/02-prepare.png)

### 3. Select the game and actual achievement cache

![Find the actual cache / 找到正确的成就缓存](docs/tutorials/v0.2.0-beta/03-discover.png)

### 4. Select one record and verify its mapping

![Select and verify one achievement / 筛选并核对一项成就](docs/tutorials/v0.2.0-beta/04-select.png)

### 5. Enter the time and create a plan

![Set time and add a plan / 设置时间并加入计划](docs/tutorials/v0.2.0-beta/05-plan.png)

### 6. Export a preview and check the original backup

![Preview and back up / 预览与备份](docs/tutorials/v0.2.0-beta/06-export.png)

### 7. Apply the plan to the correct local cache

![Apply and verify the local write / 写入本地缓存并回读](docs/tutorials/v0.2.0-beta/07-write.png)

### 8. Check whether Steam actually unlocked the achievement

![Check Steam account status / 检查 Steam 账号成就状态](docs/tutorials/v0.2.0-beta/08-verify.png)


## Experimental synchronization (development branch)

For Steam Valhalla, Sync diagnostics can attempt a session using the installed signed Ubisoft Connect SDK, without requiring the game executable itself for the SDK call. Live server synchronization is unverified. See [experimental instructions and limitations](docs/ubisoft-sync.md).
