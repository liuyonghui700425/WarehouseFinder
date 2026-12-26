# WarehouseFinder Free

**English** · [简体中文](README.zh-CN.md) · [Deutsch](README.de.md)

> **Built by a warehouse worker, for warehouse workers.**

Windows x64 · Standalone · v1.0.0

## Scan once in your usual software. Get an alert when a barcode matches.

WarehouseFinder checks each scan against your list in the background. **Your ERP, WMS or Excel worksheet receives the barcode as usual.** When a barcode matches, a pop-up shows the item and what to do next. If the barcode is not on your list, there is no pop-up or sound.

- **Keep your software unchanged.** No plug-in or API integration is required.
- **Keep your normal workflow.** Import your target list, start monitoring and minimize WarehouseFinder. Leave the cursor in your usual input field.
- **No second scan.** The same scan enters the barcode in your work application and checks it against your list.

## Free download

[Download WarehouseFinder Free 1.0.0 for Windows x64](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/WarehouseFinder-1.0.0-windows-x64.zip) · [SHA256](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/SHA256SUMS.txt)

**Portable Windows app · No installation required.** Extract the entire ZIP and run `WarehouseFinder.exe`. No Python or Excel installation is needed. The app writes local data and preferences.

![WarehouseFinder with a two-item demo list](images/main.png)

![Demo match alert](images/match.png)

## On the warehouse floor

**Receiving returns.** Suppose quality control needs you to set aside 20 specific products among thousands of returns. Import those 20 barcodes before your shift. When you scan `WF-001` into the ERP receiving screen, the code goes into the usual field and WarehouseFinder displays **Send to quality control**. Set the item aside and continue receiving. You do not have to memorize the list or look up each item in Excel.

**Recovering spare parts.** A repair station needs a hardware kit from a particular model of shoe cabinet. Add the model barcode and the instruction **Remove the hardware kit and send it to Station 3**. The instruction appears when that model comes through your normal returns process.

WarehouseFinder checks items as you scan them. It does not locate stock or change inventory quantities.

## Try it with two barcodes

1. Extract the ZIP to a writable folder. Keep `_internal` beside `WarehouseFinder.exe`.
2. On a fresh installation import [WarehouseFinder-demo.xlsx](WarehouseFinder-demo.xlsx). **Importing replaces the active list.** Export existing work first.
3. Choose **Search Code** for matching and **Instructions** for emphasis. Leave expiry unset unless you have an actual deadline. An order date can make the whole list expire.
4. Start monitoring and switch to a blank text editor. Use a keyboard-mode scanner configured to send Enter after each barcode.

| Scan | What appears in the editor | WarehouseFinder |
| --- | --- | --- |
| `WF-001` | `WF-001` once | A pop-up says **Send to quality control** |
| `WF-999` | `WF-999` once | No pop-up or sound |

Stop monitoring when finished. Test your own workstation before relying on alerts.

## Using your own data

Import XLSX, XLSM (saved values) or UTF-8 CSV. Format identifiers as text to keep leading zeros. Select table, pop-up and highlighted fields separately. Matching rows for the same code appear together. The alert can close automatically or manually. Export the list and match history separately.

By default, scans require at least three characters, Enter, gaps of at most 300 ms and a mean character interval below 80 ms. Fast typing may trigger alerts. If an expected alert does not appear, check the keyboard layout, scanner suffix, matching column and expiry dates.

For Windows 10/11 x64 with the Microsoft Visual C++ v14 x64 runtime. If VCRUNTIME140.dll or VCRUNTIME140_1.dll is missing, use the x64 installer from [Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170). Avoid third-party DLL sites. Read the [third-party notices](THIRD_PARTY_NOTICES.md) before use.

## Offline help in 11 languages

Press **F1** for help in 简体中文, English, Deutsch, العربية, Türkçe, Polski, Română, Français, Italiano, Español or Magyar.

## Updates

Exit the app first. Keep a private copy of the old folder including `data`. Extract the new build to a fresh folder, copy your old `data` folder into it before first launch, then check lists and history. Never upload that folder. See [Changes](CHANGELOG.md).

## License and privacy

**Free forever for personal and internal business use**, including multiple workstations. No registration, activation or subscription. The standalone source is available for inspection under the included terms. See [software use terms](LICENSE.md).

**Monitoring processes keyboard input in other applications.** Stop before entering sensitive information. See [Privacy](PRIVACY.md) and [Reporting issues](SECURITY.md).

© 2026 Liu Yonghui. All rights reserved.
