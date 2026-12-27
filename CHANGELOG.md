# v0.3.1-beta — Localization preview

- Keep original achievement names when no official Chinese name exists; translate requirements independently.
- 277 verified bilingual definitions across four games and 139 supplemental curated requirements across six older games.
- Public Steam catalog refresh, persistent offline cache, search by Chinese requirement and separate Steam permission diagnostics.
- New illustrated bilingual guide. Windows build and unit tests passed; full-series offline coverage remains unverified.

# v0.3.0-beta

- Experimental opt-in Steamworks worker for uninstalled catalog titles, account/license/AppID verification, real achievement status retrieval and permission diagnostics.
- Only confirmed locked, client-writable achievements can be submitted. Server/unknown permissions blocked; Steam callback and fresh read required.
- Local system WinTrust validates Valve-signed runtime DLLs; not bundled. No credentials or Ubisoft impersonation.
- Offline synthetic tests, local Valhalla schema diagnosis (94 protected entries), and versioned bilingual illustrated guide. No live Steam unlock or headless Ubisoft synchronization verified.

# Changelog

## 0.2.0-beta — Public release

- 21 Steam title entries and 929 public achievement IDs across 18 titles.
- English and Simplified Chinese GUI, switchable from the header.
- Strict variable-length achievement record parsing and validation.
- Local timestamp plan, multi-selection, backups, hashes and explicit local apply.
- Standalone Windows x64 EXE, portable ZIP, per-user MSI, and source ZIP.
- Public repository excludes private saves, local cache records, localized publisher text, and credentials.
- Default CI uses synthetic fixtures; local diagnostics are opt-in.

**Known limitations:** Individual Ubisoft ID mappings and service-side synchronization are not fully validated. MSI is unsigned; do not disable OS security. Server-side timestamp editing is not promised. Some games only show API identifiers until Steam stores a local schema.
