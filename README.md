<p align="center"><img src="docs/brand.svg" alt="AC Achievement Workbench" width="850"></p>

# AC Achievement Workbench

**A local-first desktop workbench for Assassin's Creed achievement caches on Steam / Ubisoft Connect.**

[简体中文](README.zh-CN.md) · [Compatibility matrix](docs/compatibility.md) · [Releases](../../releases) · [Report an issue](../../issues/new/choose)

AC Achievement Workbench helps inspect local achievement records, compare them with Steam's achievement definitions and prepare explicit timestamp-editing plans. It is designed for researchers, modding enthusiasts and players investigating local achievement-cache issues. It is an independent community project, not affiliated with Valve or Ubisoft.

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

1. Run the standalone application or install the MSI. No administrator access is requested by the program itself.
2. Select a game. The program identifies candidate local Ubisoft cache files and Steam definitions; it does not automatically modify either.
3. Review the candidate Ubisoft ID mapping. A Steam API-name suffix is **not** proof of a matching Ubisoft ID.
4. Select entries, choose local time using `YYYY-MM-DD HH:MM:SS`, and add a plan. Set an interval for batch timestamps if desired.
5. Use **Preview & export copy** before considering a direct apply. Review the backup and manifest.

The app does not alter the operating-system clock, inject into game processes, install hooks, request Steam or Ubisoft passwords, or automatically contact either service with local account data.

## Important: local records are not server achievements

Steam and Ubisoft may reject, ignore or overwrite edited local records. The public Steamworks interface exposes achievement status and unlock-time retrieval, but does not expose a general method for setting arbitrary historical server unlock timestamps. No account safety, synchronization, or online unlock result is guaranteed. Editing a local cache may violate platform rules. Use only where you have authorization and understand the consequences. Backups restore local files, not changes already synchronized by a service.

Only candidate mappings with known numeric formats are prefilled, and they require explicit confirmation. See the [compatibility matrix](docs/compatibility.md) for the actual evidence level. Unmapped entries are not silently assigned arbitrary IDs.

## Build and test

```powershell
py -3.12 -m unittest -v test_workbench.py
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
