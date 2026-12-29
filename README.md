# MenubarX AdBlock

Daily native WebKit rules for MenubarX. The [latest release](https://github.com/6XStudio/MenubarX-AdBlock/releases/latest) contains:

- [global.json](https://github.com/6XStudio/MenubarX-AdBlock/releases/latest/download/global.json) — EasyList
- [china.json](https://github.com/6XStudio/MenubarX-AdBlock/releases/latest/download/china.json) — EasyList with EasyList China
- [version.json](https://github.com/6XStudio/MenubarX-AdBlock/releases/latest/download/version.json) — release tag, source versions, counts, sizes and SHA-256 digests

Fetch the manifest first, then use its tag in `releases/download/<tag>/<region>.json`. Verify the digest before installing. Keep the last working list if an update fails.

## Sources and license

The EasyList authors (https://easylist.to/) and [EasyList China contributors](https://github.com/easylist/easylistchina) maintain the [base](https://easylist-downloads.adblockplus.org/easylist.txt) and [Chinese supplement](https://easylist-downloads.adblockplus.org/easylistchina.txt). Under the [EasyList licensing terms](https://easylist.to/pages/licence.html), the adapted lists are distributed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). We combine the Chinese edition, convert to Safari 15 native JSON with [AdGuard SafariConverterLib](https://github.com/AdguardTeam/SafariConverterLib), omit unsupported advanced rules and normalize JSON. No script injection.

## Operations

Run **Publish rules** manually or let the daily schedule run. Check Actions if the latest release is stale. GitHub may disable schedules after 60 days of repository inactivity. To roll back, mark a previous verified release as latest and pause the workflow while investigating.

On Apple Silicon macOS, use the pinned converter and input filenames from the workflow in a temporary directory. Run `python3 /path/to/build.py` there. An optional previous manifest named `previous.json` enables comparison. Only changed, validated pairs are published.
