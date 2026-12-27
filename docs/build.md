# Windows 打包指南

[项目首页](../README.md) · [开发与测试](development.md) · [发布记录](../CHANGELOG.md)

本文适用于 `main` 分支。从发布页下载的旧版源码请使用对应版本的构建说明，例如 [v1.2.0 测试与打包](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/blob/v1.2.0/README.md#测试与打包)。

## 构建环境

- Windows x64、PowerShell 和 64 位 Python，建议使用带 Tkinter 和 Tcl/Tk 的 Python 3.12。
- 按[源码运行说明](development.md#从源码运行)获取项目，进入仓库根目录。修改代码后，建议先[运行测试](development.md#运行测试)。
- 构建脚本使用独立的 `.venv-build` 环境。首次安装依赖时需要能访问 Python 包源。

## 构建单文件版

在仓库根目录打开 PowerShell，执行以下命令。

```powershell
.\scripts\build.ps1
```

如果需要指定 Python 解释器，首次创建构建环境时可以传入 `-Python`，例如 `.\scripts\build.ps1 -Python 'C:\Python312\python.exe'`。已有的 `.venv-build` 会被复用。

[构建脚本](../scripts/build.ps1) 使用[构建依赖清单](../scripts/requirements-build.txt) 安装 PyInstaller 和[运行依赖](../requirements.txt)。[PyInstaller 配置](../scripts/OCSLocalBank.spec) 从 [`bank_server.py`](../ocs_bank/bank_server.py) 读取版本号，打包[桌面入口](../ocs_bank/__main__.py)、[题库](../ocs_bank/data/seed.json)、[图标和背景](../ocs_bank/assets/)。

## 构建产物与校验

构建结果位于仓库根目录的 `dist/`。以当前版本为例，会生成以下两个文件。

| 文件 | 用途 |
| --- | --- |
| `OCS-Local-Question-Bank-v1.2.0-windows-x64.exe` | 可独立运行的 Windows 单文件版 |
| `SHA256SUMS.txt` | 本次构建生成的 EXE 校验值 |

```powershell
Get-FileHash .\dist\OCS-Local-Question-Bank-v1.2.0-windows-x64.exe -Algorithm SHA256
Get-Content .\dist\SHA256SUMS.txt
```

将 `Hash` 与同一批次校验文件里的值对照。自行打包的 EXE 可能与已发布的文件具有不同的哈希值。[v1.2.0 发布验证记录](validation/v1.2.0.json) 仅适用于发布页提供的原始文件。

退出正在运行的题库程序，再双击新生成的 EXE。确认窗口能显示背景图、题目数量与打包的题库一致（默认 150 道），点击“检测连接”检查本机查询。
