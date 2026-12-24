# Steam mode without installing the game: complete walkthrough (v0.3.0-beta)

**Important limitation:** this mode attempts a short Steamworks session for an uninstalled title using a locally available Valve-signed runtime. Steam can reject session initialization or writes; it is not a Ubisoft Connect game session. The inspected local Valhalla schema has 94 protected achievements, including the new entries 93 and 94. Simulated Steam activity cannot directly unlock them. Arbitrary historical timestamps remain local-cache-only, not guaranteed server values.

## 1. Download and run

1. Open [v0.3.0-beta Releases](https://github.com/observer233/ac-achievement-workbench/releases/tag/v0.3.0-beta) and expand Assets.
2. Download `AC-Achievement-Workbench-v0.3.0-windows-x64.exe`, the MSI installer, or extract the portable ZIP. Compare SHA256SUMS.txt. This beta is unsigned; investigate unfamiliar warnings rather than disabling security software.
3. Run the application. The target game may be uninstalled, but the Steam client must be installed, online and signed into an account with a valid license.

![Choose the new Windows EXE](01-download.png)

## 2. Open Steam mode

1. Select the exact title in the left catalog, including uninstalled games (Valhalla AppID 2208920).
2. Click **Steam mode (no install)**. This opens a separate dialog; the original local-cache mode remains available.
3. Initially the tool reads only local login records, installation state, public definitions and permissions. It does not start a game, open a Steam session or change achievements.

![Select the uninstalled title and open Steam mode](02-mode.png)

## 3. Confirm account and attempt to read Steam achievements

1. Select the currently active SteamID64. Where multiple historical logins exist, verify the correct account rather than guessing.
2. Wait for a Valve-signed Steamworks runtime. The tool searches regular Steam library folders and does not bundle or distribute Valve DLLs. If automatic discovery fails, click **Choose runtime** and select a compatible Windows signature-verified `steam_api64.dll`. Without it, local permissions remain readable but online sessions stop.
3. Click **Read Steam achievements** and confirm the short Steamworks session. Steam may briefly display the game as running and record a little playtime; it will not start Ubisoft Connect or write achievements. The session checks the actual account, AppID, online state and license. A mismatch or missing license stops the operation.
4. The table shows the actual Steam status and reported time for records read successfully. Unread records are marked Not read, not Locked. **Open Steam achievement page** independently checks the account.

![Confirm the account, runtime and read session](03-read.png)

## 4. Inspect achievement permissions

1. Search `ACValhalla_Ach_93` or `ACValhalla_Ach_94`.
2. Permission 0 is client-writable if Steam accepts it. Nonzero is protected. Unknown is blocked.
3. The inspected Valhalla schema marks both new achievements permission 2, and all 94 local definitions protected. This mode reads and diagnoses them but cannot submit them. No account write is necessary to establish that limitation.
4. Protected achievements require the authorized game/service. No verified official way to sync modified Ubisoft caches merely by running its launcher has been established. The mode does not impersonate Ubisoft, bypass permission or claim a false unlock.

![Valhalla protected achievement permissions](04-permissions.png)

## 5. Submit only client-writable entries (not the two Valhalla entries)

1. Successfully read Steam progress first. Select only verified locked, permission-0 entries (one or a small selection, at most 20).
2. Click **Submit selected client-writable achievements**, review and confirm the exact account and selected entries. The operation never clears existing achievements, changes the clock or chooses historical server unlock times.
3. The worker checks the Steam storage callback, then makes a separate read-only session. If submission or readback is unconfirmed, stop and check the Steam page instead of retrying blindly.
4. A successful Steam store callback plus fresh read is reported as confirmed submission; independently verify the account page. This is not proof of Ubisoft synchronization or a guarantee of account safety or reversibility.

![Illustrative client-writable entry, not a Valhalla bypass](05-submit.png)

## Protected title fallback and troubleshooting

- If the game is installed, **Launch game normally** starts the actual game via Steam; the existing [eight-step local-cache guide](../v0.2.0-beta/guide.en.md) explains backup and verification.
- Without installation, no verified Ubisoft headless-sync mechanism is claimed. A cloud gaming service that offers the same Steam edition can be considered for legitimate online achievement synchronization, where supported; it cannot automatically access locally edited spool files.
- If new content requires a new accomplishment, normal synchronization cannot substitute for earning it. Contact official support for legitimately earned achievements missing online.
- No account / multiple accounts: sign in, reopen and verify the correct SteamID.
- No compatible signed runtime: select one from a trustworthy local source, not an unknown DLL download.
- Initialization refused: confirm the client is online, license is valid; Steam may reject sessions for uninstalled apps. Stop if refused.
- Unknown or protected permission: read/diagnostics only.
- Missing website result: refresh and check; do not retry blindly.

**Validation:** offline synthetic worker, protection, callback, read and existing backup tests pass. On a local machine, the public Valhalla schema and Valve runtime signature were checked without opening a real account session, submitting achievements or validating Ubisoft synchronization. Tutorial images are diagrams based on actual control names with illustrative data, not private account screenshots.
