# WarehouseFinder Free

> **Built by a warehouse worker, for warehouse workers.**

[简体中文](README.zh-CN.md) · Windows x64 · Standalone · v1.0.0

**Portable Windows app · No installation required.** Extract the entire ZIP and run `WarehouseFinder.exe`. No Python or Excel installation is needed. The app writes local data and preferences.

[Download WarehouseFinder Free 1.0.0 for Windows x64](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/WarehouseFinder-1.0.0-windows-x64.zip) · [SHA256](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/SHA256SUMS.txt)

**Free forever for personal and internal business use**, including multiple workstations. No registration, activation or subscription. The standalone source is available for inspection under the included terms. See [software use terms](LICENSE.md).


Find items **as they pass through your normal workflow**. Import a watchlist, then scan into your usual receiving system. A matching code brings up its instructions. A miss stays silent. The app does not locate stock or update inventory.

![WarehouseFinder with a two-item demo list](images/main.png)

For Windows 10/11 x64 with the Microsoft Visual C++ v14 x64 runtime. If VCRUNTIME140.dll or VCRUNTIME140_1.dll is missing, use the x64 installer from [Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170). Avoid third-party DLL sites. Read the [third-party notices](THIRD_PARTY_NOTICES.md) before use.

## Try a sample
1. Extract the entire Windows package to a writable local folder. Keep `_internal` beside `WarehouseFinder.exe`. No separate Excel or Python installation is needed for normal use.
2. On a fresh installation import [WarehouseFinder-demo.xlsx](WarehouseFinder-demo.xlsx). **Importing replaces the active list.** Export existing work first.
3. Choose **Search Code** for matching and **Instructions** for emphasis. Leave expiry unset unless you have an actual deadline. An order date can make the whole list expire.
4. Start monitoring. Switch to a blank text editor and scan `WF-001` with an Enter suffix. Check that the editor receives it once and the alert reads **Send to quality control**. Scan `WF-999` to check a miss. Stop monitoring when finished.

![Demo match alert](images/match.png)

## Using your own data
Import XLSX, XLSM (saved values) or UTF-8 CSV. Keep leading zeros by formatting identifiers as text. Select visible, popup and highlighted columns separately. Matching rows for the same code appear together. The alert can close automatically or manually. Export the list and match history separately.

Use a keyboard-mode scanner. By default a scan needs at least three characters, Enter, gaps up to 300 ms and a mean character interval below 80 ms. Fast typing may trigger alerts. Check the keyboard layout, scanner suffix and expiry column if a match is missing. Test your own workstation before relying on alerts.

**Monitoring processes keyboard input in other applications.** Stop before entering sensitive information. See [Privacy](PRIVACY.md) and [Reporting issues](SECURITY.md).

## Guides
Press **F1** for offline help in 简体中文, English, Deutsch, العربية, Türkçe, Polski, Română, Français, Italiano, Español or Magyar.

## Updates
Exit the app first. Keep a private copy of the old folder including `data`. Extract the new build to a fresh folder, copy your old `data` folder into it before first launch, then check lists and history. Never upload that folder. See [Changes](CHANGELOG.md).

© 2026 Liu Yonghui. All rights reserved.
