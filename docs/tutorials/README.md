# Versioned visual tutorials

Each new tagged release must include `docs/releases/<tag>.md` and at least two version-specific images in `docs/tutorials/<tag>/` referenced at the bottom of its notes. These should explain the actual user workflow, particularly new or changed features. Prefer real screenshots taken with synthetic data, or clearly labelled operation diagrams that match actual control labels. Do not include private account data. Include English and Simplified Chinese captions at minimum.

1. Copy `docs/releases/TEMPLATE.md` to the new tag's Markdown filename and update the notes.
2. Add PNG images under a new version directory (preserve old versions for existing releases). For the initial beta, `docs/generate_tutorials.ps1` reproduces the illustrations without opening the application or capturing a desktop. Adapt it or create new images for actual new features; do not simply change the version label on outdated diagrams.
3. Inspect every image at normal size. Update the English and Simplified Chinese README tutorial sections to the latest set and update language guides when relevant.
4. The release workflow validates that images exist, uses commit-pinned raw image links in release notes, and publishes the notes with the build. A separate manual workflow can refresh existing release notes without rebuilding or overwriting the binaries.

Initial tutorial: [v0.2.0-beta](../releases/v0.2.0-beta.md).
