# Local data and keyboard input

While monitoring is enabled, WarehouseFinder receives Windows Raw Input keyboard events in the background. It checks timing, device streams and a lookup tree of active codes. It does not need exclusive access to a scanner. Rapid manual typing can look like a scan. Devices without a device identifier share a stream. Stop monitoring before passwords or confidential work. Minimizing does not stop monitoring.

The standalone application is designed for local use. It has no application-level upload, analytics or cloud account feature. Unmatched keystrokes are not written to a typing log. Matches may include all original columns, including hidden fields, source names, timestamps, counts, Windows usernames and workstation names.

* `data/WarehouseFinder.db` beside the executable contains business data. Replacing a list may leave history and snapshots. Do not treat hiding a field or deleting a row as secure erasure.
* `%LOCALAPPDATA%/WarehouseFinder` holds preferences such as language, alerts and monitoring settings.
* Exports, screenshots and copies are separate files. Protect access to these and to the database through the Windows account and folder permissions.

To remove the application, exit it, retain necessary records privately and remove the application directory and per-user settings only when no longer needed. Check other copies of exports separately.

中文摘要：监听期间程序会处理其他窗口的键盘事件。最小化不停止监听。请在输入敏感信息前停止。清单、隐藏列、命中快照、用户名和电脑名等可能保存在本机。反馈问题请使用虚构清单。
