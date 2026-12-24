# Contributing

Thanks for helping improve compatibility. Please keep reports reproducible and do not send player data.

1. Fork the repository and work on a branch.
2. Run `py -3.12 -m unittest -v test_workbench.py`.
3. Document the title, Steam AppID, Ubisoft candidate game ID and evidence for a mapping change.
4. Use synthetic binary fixtures. Do not include player IDs, saves, authentication data, personal paths or third-party artwork.
5. Clearly distinguish parsing, mapping and server-side behavior. Never represent an unverified mapping as confirmed.
