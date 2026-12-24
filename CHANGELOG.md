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
