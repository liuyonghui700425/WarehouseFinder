# WarehouseFinder Free · 我找到了

> **由仓库工作人员开发，为仓库工作人员服务。**

[English](README.md) · Windows x64 单机版 V1.0.0

**绿色便携版，免安装。** 完整解压 ZIP 后双击 `WarehouseFinder.exe` 即可使用，无需安装 Python 或 Excel。运行时会在本机保存数据和偏好设置。

[下载 Windows x64 单机版 V1.0.0](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/WarehouseFinder-1.0.0-windows-x64.zip) · [校验值](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/SHA256SUMS.txt)

**单机版永久免费**。允许个人使用和企业内部多台电脑部署。无需注册、激活或订阅。单机版源码可公开查阅。详见[使用许可](LICENSE.md)。


在退货收货、质检拦截和配件回收时，工作人员可以继续向原有工作系统扫码。遇到清单中的商品，程序会显示处理指令。未命中时保持静默。程序不会定位库存或修改仓库系统里的数量。

![示例主界面](images/main.png)

面向 Windows 10/11 x64。需要 Microsoft Visual C++ v14 x64 运行库。若提示缺少 VCRUNTIME140.dll 或 VCRUNTIME140_1.dll，请通过 [Microsoft 官方页面](https://learn.microsoft.com/zh-cn/cpp/windows/latest-supported-vc-redist?view=msvc-170) 获取 x64 安装程序。请勿从第三方网站单独下载 DLL。请先阅读[第三方组件说明](THIRD_PARTY_NOTICES.md)。

## 首次试用
1. 将程序包完整解压到有写入权限的本地目录，保留 _internal 文件夹，启动 WarehouseFinder.exe。
2. 在空白安装中导入[示例清单](WarehouseFinder-demo.xlsx)。导入会替换当前清单，已有数据请先导出。
3. 匹配列选 Search Code，重点提示选 Instructions。有效期留空。不要把订单日期当作有效期。
4. 点击开始监听，切换到空白记事本。用键盘模式扫描枪扫 WF-001，确保扫码以回车结束。记事本应正常收到一次编号，弹窗提示送往质检。扫 WF-999 应无弹窗。
5. 完成后停止监听。按 F1 查看当前语言的完整帮助。

![示例提醒](images/match.png)

支持 XLSX、XLSM 和 UTF-8 CSV。带前导零的编号请按文本保存。默认至少 3 个字符，间隔不超过 300 毫秒，平均字符间隔低于 80 毫秒。快速手打也可能触发。未弹窗时请检查键盘布局、回车后缀、匹配列及有效期。

监听时会处理其他窗口的键盘输入，输入密码前请停止监听。请阅读[数据说明](PRIVACY.md)和[反馈须知](SECURITY.md)。

升级前退出并私下保留旧目录。将新版解压到新目录，首次启动前复制旧 data 文件夹，打开后核对清单和记录。不要向他人发送使用过的程序目录。

© 2026 Liu Yonghui。保留所有权利。
