---
layout: default
title: "ai2fm Guides: scripts and FileMaker files"
permalink: /guides/
---

# ai2fm Guides: scripts and FileMaker files

The companion files of the ai2fm guides on [ai2fm.com](https://ai2fm.com/guide.html). Each guide has its own folder with:

- **The FileMaker file or files** it uses, and a ZIP holding them. Each file has a `.sha256` file beside it, so you can check your download.
- **The `.fmscript` files** as they stand at the end of that guide. Click a script to read it coloured, as in the editor; its page has the download link.

The same script name holds a different text in each folder, on purpose: each folder keeps the script as that guide leaves it.

## 1. Copy your first script

➡️ **[Read the guide](https://ai2fm.com/copy-your-first-script.html)**  ·  [Download the files (ZIP)](copy-your-first-script/ai2fm-first-script.zip)

| File | What it is |
|---|---|
| [`ai2fm-first-script-start.fmp12`](copy-your-first-script/ai2fm-first-script-start.fmp12) | The file you start with. |
| [`ai2fm-first-script-finished.fmp12`](copy-your-first-script/ai2fm-first-script-finished.fmp12) | The same file at the end of the guide. |
| [`nonTransactionalCreation_bare.fmscript`](copy-your-first-script/scripts/nonTransactionalCreation_bare.md) | The script **as copied from FileMaker**: one step per line, no indent, nothing changed. |
| [`nonTransactionalCreation_claude.fmscript`](copy-your-first-script/scripts/nonTransactionalCreation_claude.md) | Step 10: Claude documents the script with comments, in a new file. |
| [`nonTransactionalCreation_bare_codex.fmscript`](copy-your-first-script/scripts/nonTransactionalCreation_bare_codex.md) | Step 12: the same request to Codex, in a new file. |
| [`onFirstWindowOpen.fmscript`](copy-your-first-script/scripts/onFirstWindowOpen.md) | The file's opening script, the same in every guide. |

## 2. More ways to move your scripts

➡️ **[Read the guide](https://ai2fm.com/more-ways-to-move-your-scripts.html)**  ·  [Download the file (ZIP)](more-ways-in-and-out/ai2fm-more-ways-in-out.zip)

| File | What it is |
|---|---|
| [`ai2fm-more-ways-in-out-start.fmp12`](more-ways-in-and-out/ai2fm-more-ways-in-out-start.fmp12) | The file you start with. |
| [`nonTransactionalCreation_bare.fmscript`](more-ways-in-and-out/scripts/nonTransactionalCreation_bare.md) | The script **formatted** in the editor: the loop body indented, and longer steps spread over several lines. |
| [`nonTransactionalCreation_bare-2026-11-30T14-36-59-539Z.fmscript`](more-ways-in-and-out/scripts/nonTransactionalCreation_bare-2026-11-30T14-36-59-539Z.md) | Steps 4–6: the new tab that `⇦FM → Text` opens for a whole script, named after the script plus a timestamp, saved as it opened. |
| [`onFirstWindowOpen.fmscript`](more-ways-in-and-out/scripts/onFirstWindowOpen.md) | The file's opening script. |

## 3. Validate and fix your code by AI

➡️ **[Read the guide](https://ai2fm.com/validate-and-fix-your-code-by-ai.html)**  ·  [Download the files (ZIP)](validate-and-fix/ai2fm-validate-and-fix.zip)

| File | What it is |
|---|---|
| [`ai2fm-validate-and-fix-start.fmp12`](validate-and-fix/ai2fm-validate-and-fix-start.fmp12) | The file you start with. |
| [`ai2fm-validate-and-fix-finished.fmp12`](validate-and-fix/ai2fm-validate-and-fix-finished.fmp12) | The same file at the end of the guide. |
| [`nonTransactionalCreation_bare.fmscript`](validate-and-fix/scripts/nonTransactionalCreation_bare.md) | The script **with Claude's fix**: `$total` now takes the record count from the script parameter, and uses 1000 when none is given. |
| [`onFirstWindowOpen.fmscript`](validate-and-fix/scripts/onFirstWindowOpen.md) | The file's opening script. |

## Check a download

On macOS or Linux, in the folder with the file:

```sh
shasum -a 256 -c ai2fm-first-script.zip.sha256
```

On Windows (PowerShell), compare the result with the `.sha256` file:

```powershell
Get-FileHash .\ai2fm-first-script.zip -Algorithm SHA256
```
