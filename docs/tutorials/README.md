# Versioned visual tutorials

Each new tagged release must include `docs/releases/<tag>.md` and at least two version-specific images in `docs/tutorials/<tag>/` referenced at the bottom of its notes. Each version must provide an end-to-end walkthrough from choosing the download to checking one record: exact buttons, prerequisite cache, mapping verification, plan, preview, apply, expected results, independent online status, troubleshooting and recovery. Document new or changed features in their actual workflow. Prefer real screenshots taken with synthetic data, or clearly labelled operation diagrams that match actual control labels. Do not include private account data. Include English and Simplified Chinese captions at minimum.

1. Copy `docs/releases/TEMPLATE.md` to the new tag's Markdown filename and update the notes.
2. Add PNG images under a new version directory (preserve old versions for existing releases). For the initial beta, `docs/generate_tutorials.ps1` reproduces the illustrations without opening the application or capturing a desktop. Adapt it or create new images for actual new features; do not simply change the version label on outdated diagrams.
3. Inspect every image at normal size. Update the English and Simplified Chinese README tutorial sections to the latest set and update language guides when relevant.
4. The release workflow validates that images exist, uses commit-pinned raw image links in release notes, and publishes the notes with the build. A separate manual workflow can refresh existing release notes without rebuilding or overwriting the binaries.

Initial tutorial: [v0.2.0-beta](../releases/v0.2.0-beta.md).

Full initial guides: [English](v0.2.0-beta/guide.en.md) · [简体中文](v0.2.0-beta/guide.zh-CN.md).

Steam mode: [v0.3.0-beta English guide](v0.3.0-beta/guide.en.md) · [简体中文](v0.3.0-beta/guide.zh-CN.md).
