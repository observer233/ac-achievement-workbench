# From downloading to checking one achievement: complete walkthrough (v0.2.0-beta)

**Two different outcomes:** the tool has verified the ability to write and read back local Ubisoft `.spool` records. A Steam or Ubisoft online achievement is a separate outcome that must be observed on the actual account. This walkthrough covers one local record, then checks the online result; it does not present local records as proven server unlocks.

## 1. Download and run

1. Open the [v0.2.0-beta release](https://github.com/observer233/ac-achievement-workbench/releases/tag/v0.2.0-beta) and expand **Assets** at the bottom.
2. For most players, choose `AC-Achievement-Workbench-v0.2.0-windows-x64.exe`. No installation or Python is needed. MSI is an installer; portable ZIP must be extracted. GitHub's automatically generated source archives are not the runnable Windows app.
3. Put the EXE in a folder you can write to. Optionally use PowerShell `Get-FileHash .\AC-Achievement-Workbench-v0.2.0-windows-x64.exe -Algorithm SHA256` and compare its value to the release's `SHA256SUMS.txt`. This beta is unsigned; investigate unexpected security warnings rather than disabling security software.
4. Double-click to run. English and Simplified Chinese can be switched from the top right.

![Choose the EXE from Assets](01-download.png)

## 2. Prepare the game, account and existing cache

1. Install and launch the game normally through Steam with the correct linked Ubisoft Connect account while online. Run the game at least once so the client can create its own local records.
2. Check the game's Steam achievements page and Ubisoft Connect to record the exact target achievement and its current status before any change.
3. Exit the game normally, then exit Ubisoft Connect from its menu (and Steam if necessary). Avoid modifying files while the launcher is synchronizing or writing them. Do not delete ordinary saves or fabricate an empty real-account cache.

![Check the target and exit clients](02-prepare.png)

## 3. Select the game and actual achievement cache

1. Select your exact game in the left catalog, such as Assassin's Creed Valhalla, and click **Rescan**.
2. Inspect the **Cache** dropdown. The application scans `%LOCALAPPDATA%\Ubisoft Game Launcher\spool\<account-folder>\<game-ID>.spool`. For Valhalla, `7013` is a Steam candidate game ID and `7013.spool` its candidate cache filename. A game ID is not an individual achievement ID.
3. If detection fails, use **Select .spool** and choose an existing cache for the correct account and title. With multiple accounts or editions, check the account folder and compatibility matrix; don't guess from the filename alone.
4. The status bar should report that it parsed cache records and the achievements table should appear. **Save folders** only displays ordinary save locations. Without a readable `.spool`, stop and allow the genuine client to create its cache through normal play.

![Select Valhalla and candidate cache](03-discover.png)

## 4. Select one record and verify its mapping

1. Start with a single entry, not Select all missing. Search by achievement name or Steam internal name, enable **Missing only**, and select one row.
2. If you see only internal names, use **Official achievements** to identify the target, or **Import Steam schema** with `appcache\stats\UserGameStatsSchema_<AppID>.bin` from your Steam installation (Valhalla AppID: `2208920`). The public Steam catalog is another source of IDs but may not include localized titles.
3. A Steam internal name's numeric suffix is not proof of the Ubisoft ID. Confirm the specific mapping using reliable evidence for the exact game and achievement. For example, comparing local records before and after legitimately earning a known achievement can identify that one record; it does not establish every other mapping. A verified mapping JSON may be imported using **Import / correct ID map**; the format is `{"appid": 2208920, "mapping": {"YOUR_VERIFIED_STEAM_API_NAME": 123}}` (replace the placeholder name and illustrative integer with verified values).
4. Confirm the selected entry is Missing and has a mapped candidate ID. Do not write unknown IDs or local-only records. The diagrams use `ACValhalla_Ach_2 → 2` as **synthetic demo data**, not a verified online mapping.

![Filter and verify the selected candidate](04-select.png)

## 5. Enter the time and create a plan

1. With the one row selected, enter a local timestamp in **Local time**, using `YYYY-MM-DD HH:MM:SS` (e.g. `2025-06-15 20:00:00`, an illustrative past time; use a valid non-future value).
2. Set **Interval (s)** to `0` for one record. Leave rewriting existing local times unchecked for the first test.
3. Click **Add to plan**. The row should show **Planned**, with your timestamp; the status bar should report one planned entry and that the original cache is unchanged. Resolve any validation warnings before continuing.

![Create a single local timestamp plan](05-plan.png)

## 6. Export a preview and check the original backup

1. Only after genuinely verifying the ID, check **I have verified candidate Ubi IDs**. If you cannot verify it, stop here.
2. Click **Preview & export copy**, verify the title, original/new sizes, one planned record, candidate ID and timestamp in the confirmation dialog, then confirm.
3. The application's `exports` folder opens to a unique output subfolder. It contains `original.spool.bak` (original backup), a separate patched `.spool` file and `manifest.json` (original/updated SHA-256 values and the plan). Keep them.
4. The original cache is unchanged. An export is not an account unlock; don't copy it over unrelated profiles or game files.

![Review the plan, output copy, backup and manifest](06-export.png)

## 7. Apply the plan to the correct local cache

1. Make sure the game and client are closed, the selected cache is the same authorized Steam candidate (for example `spool\correct-account-folder\7013.spool`), and the backup is retained. Keep the plan and confirmed mapping selected.
2. Click **Back up & apply to cache**, not Preview & export copy. Review the game, one record, time, and warning and confirm. The program backs up the file, replaces the selected cache and checks it by reading it back.
3. Successful local writing displays **Local cache written and checked. Backup: … Server synchronization is unverified.** The row should show **Recorded** and the planned local time. This is the evidence of a local write, not online unlock proof.
4. If direct apply is disallowed, the selected file does not meet the Steam-candidate protections; do not bypass them. If the source changed, close the clients normally, rescan, and recheck the plan before trying again.

![Apply the plan and confirm local readback](07-write.png)

## 8. Check whether Steam actually unlocked the achievement

1. Close the workbench. Launch the same game normally through Steam, online, with the same linked account. Allow the client's ordinary sync, exit normally, then relaunch or refresh the Steam achievements page.
2. Check whether that specific previously locked achievement is now unlocked on Steam, and note the date/time shown. Also check Ubisoft Connect. **Only a real unlocked status on the Steam account counts as a successful Steam unlock.** A Recorded row in this workbench alone does not count.
3. If the target remains locked, the local timestamp differs from the displayed server time, or the cache is overwritten, record what happened and stop repeated writes. [Ubisoft's community support guidance](https://steamcommunity.com/app/289650/discussions/1/707749927473950548/) discusses ordinary online game launch/exit sync; it does not establish that modified caches will synchronize. Report a sanitized issue or contact official support.
4. To restore the local original, close the client/game, confirm the exact destination matches the manifest and that no later progress needs preserving, and restore only that operation's `original.spool.bak` to the same cache. Do not replace ordinary saves. Server-side changes cannot necessarily be restored.

![Local readback versus observed online unlock](08-verify.png)

## Troubleshooting

| Symptom | Action |
| --- | --- |
| No `.spool` found | Start the correct game online normally, exit, verify the account folder and rescan. Stop if there is no existing valid cache. |
| Only internal Steam names | Import the local schema for the exact AppID or consult official achievements. |
| Unmapped achievement | Obtain reliable evidence for the specific Ubisoft mapping. Do not write unknown IDs. |
| No achievement after Add to plan | Expected: the plan does not write the cache. |
| Export does not unlock anything | Expected: export creates only a separate copy and backup. |
| Local write succeeded, Steam still locked | Local result only. Do not claim a server unlock or repeatedly overwrite files. |
| Steam time differs | Server unlock times may differ from locally encoded values. |

### Reproduced validation

An isolated disposable synthetic `7013.spool` began with record ID 1 only. The program's actual export, backup and write functions added synthetic record ID 2 at `2025-06-15 20:00:00`. The original remained unchanged during export, the original backup was byte-for-byte identical and the new ID/time were read back successfully after apply. **This test passed locally, without modifying any real game/account files. It does not establish an online Valhalla ID mapping or server unlock.**
