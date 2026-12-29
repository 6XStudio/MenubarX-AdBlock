# MenubarX AdBlock

Native WebKit rules for MenubarX. Each monthly update is a single commit on [main](https://github.com/6XStudio/MenubarX-AdBlock/commits/main/).

| File | Contents | Download |
| --- | --- | --- |
| [global.json](global.json) | EasyList | [Raw](https://raw.githubusercontent.com/6XStudio/MenubarX-AdBlock/main/global.json) |
| [china.json](china.json) | EasyList with EasyList China | [Raw](https://raw.githubusercontent.com/6XStudio/MenubarX-AdBlock/main/china.json) |
| [version.json](version.json) | Release ID, source versions, counts, byte sizes and SHA-256 digests | [Raw](https://raw.githubusercontent.com/6XStudio/MenubarX-AdBlock/main/version.json) |

Each rule occupies one line. For changes too large for GitHub's web viewer, run `git log -p -- global.json` or `git log -p -- china.json`. Verify downloaded assets against the manifest. Keep the last working list if a download fails or cached versions disagree.

## Sources and license

The EasyList authors (https://easylist.to/) and [EasyList China contributors](https://github.com/easylist/easylistchina) maintain the [base](https://easylist-downloads.adblockplus.org/easylist.txt) and [Chinese supplement](https://easylist-downloads.adblockplus.org/easylistchina.txt). Under the [EasyList licensing terms](https://easylist.to/pages/licence.html), the adapted lists are distributed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). We combine the Chinese edition, convert to Safari 15 native JSON with [AdGuard SafariConverterLib](https://github.com/AdguardTeam/SafariConverterLib), omit unsupported advanced rules and normalize JSON. No script injection.

## Operations

**Update monthly rules** runs on the first of each month at 03:23 UTC and supports manual runs. It checks rule counts and compiles both lists with WebKit before committing changes. Unchanged results produce no commit. The first numbered release starts at 1. Each changed publication increments `releaseID` once for both regions. A lower source version stops automatic publication.

To roll back, start on up-to-date main and run `python3 release.py --rollback <known-good-commit>` on macOS. This validates both historical assets and prepares a fresh release with the historical source versions and a higher ID. Review and commit `global.json`, `china.json` and `version.json` together. A plain Git revert reuses an old ID and clients will ignore it.

On Apple Silicon macOS, copy the current manifest, pinned converter and inputs from the workflow into a temporary directory. Run `python3 /path/to/build.py` there. Review the resulting JSON files together.
