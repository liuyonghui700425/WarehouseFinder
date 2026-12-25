# Third-party notices · WarehouseFinder Free 1.0.0

Third-party components retain their own licenses. The application's restrictions apply to WarehouseFinder itself and do not narrow rights granted by those licenses. The Windows ZIP includes the texts under `licenses/` and in the Tk runtime. These are notices for the binary distribution, separate from the application source terms.

## Windows components

This package targets Windows 10/11 x64. Windows supplies the Universal CRT. The Microsoft Visual C++ v14 x64 runtime is a separate prerequisite available from [Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170). No separate Microsoft runtime DLLs are supplied in this release ZIP.

The additional Windows binary conditions in `licenses/Python.txt` apply to Microsoft Distributable Code incorporated in Python binaries. As conditions of use and permitted internal deployment, keep notices intact, do not imply Microsoft endorsement, distribute Microsoft code only for Microsoft platforms and do not use it in malicious, deceptive or unlawful programs. Pass these conditions on to internal recipients and require compliance. Microsoft products are subject to Microsoft's own terms.

## Application dependencies

| Component | Included materials in the ZIP |
| --- | --- |
| CPython 3.14.6 | Python.txt with PSF and historical terms, Windows-specific terms and notices for bundled libraries. python-licenses.txt contains the CPython documentation acknowledgements. |
| PyInstaller 6.22.3 | pyinstaller-COPYING.txt including its bootloader exception. The bundled bootloader is unmodified. |
| openpyxl 3.1.5 | openpyxl-LICENCE.rst.txt |
| et_xmlfile 2.0.0 | et_xmlfile-LICENCE.rst.txt, et_xmlfile-LICENCE.python.txt and et_xmlfile-AUTHORS.txt |
| pywin32 312 | pywin32-License.txt for the Win32 modules |
| Pillow 12.2.0 | Pillow-LICENSE.txt includes upstream wheel notices for bundled image libraries. |
| Tcl and Tk 8.6.15 | Tcl.txt and _internal/_tk_data/license.terms |
| OpenSSL 3.5.7 | OpenSSL.txt, Apache License 2.0. Copyright The OpenSSL Project Authors. |
| SQLite 3.50.4 | SQLite core is dedicated to the public domain. See https://sqlite.org/copyright.html |
| Expat 2.8.1, libffi 3.4.4, mpdecimal 4.0.0 | Expat.txt, libffi.txt, mpdecimal.txt |
| zlib-ng 2.2.4, zlib, XZ Utils 5.2.5 (liblzma) | zlib-ng.txt, zlib.txt and xz.txt. No XZ command-line utilities are included. |
| bzip2, Zstandard and Unicode data | Python.txt, python-licenses.txt and unicode.txt |

Additional source URLs and file hashes are listed in licenses/SOURCES.txt. The Pillow wheel includes notices for more components than may be loaded by this app. Those notices are retained in full.

This software is based in part on the work of the Independent JPEG Group.

The FreeType Project (https://freetype.org) is acknowledged under the FreeType License where applicable. The included Pillow license file also contains the notices for Brotli, HarfBuzz, Little CMS, libavif, libjpeg-turbo, libpng, libwebp, OpenJPEG, TIFF, XZ and zlib-ng. No endorsement by any upstream project is implied.

## 中文说明

第三方组件各自适用原许可。单机版许可不限制第三方原许可授予的权利。完整许可材料保存在下载包的 licenses 目录及 Tk 运行目录中，请保留这些文件。

本包面向 Windows 10/11 x64，不单独提供微软运行库 DLL。缺少 Visual C++ 运行库时，请通过微软官方渠道安装 x64 版本。Python Windows 版中集成的微软可分发代码受 Python.txt 中的附加条款约束。使用及内部部署时须保留原声明，不暗示微软背书，仅面向微软平台分发相关代码，不用于恶意、欺骗或非法程序。内部部署时请向接收者传递上述条件并要求遵守。
