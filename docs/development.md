# 开发与测试

[项目首页](../README.md) · [项目结构](#项目结构) · [HTTP 接口](api.md) · [Windows 打包](build.md)

## 从源码运行

以下命令适用于 v1.2.1 和当前 `main` 分支，以 Windows x64、Python 3.12 和 PowerShell 为例。旧版源码的目录结构不同，请参考对应版本的说明，例如 [v1.2.0 使用说明](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/blob/v1.2.0/README.md#从源码运行)。

```powershell
git clone https://github.com/mrunderstand666/ucas-engineering-ethics-ocs.git
Set-Location ucas-engineering-ethics-ocs
```

后续命令均在项目根目录执行。图形界面和命令行服务任选其一，默认使用同一个端口。

### 图形界面

Python 需包含 Tkinter 和 Tcl/Tk。首次运行时创建虚拟环境，按 [`requirements.txt`](../requirements.txt) 安装 Pillow。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m ocs_bank
```

### 命令行服务

命令行服务只依赖 Python 标准库。以下命令依次显示版本、检查题库、使用内置题库启动服务。

```powershell
python -m ocs_bank.bank_server --version
python -m ocs_bank.bank_server --check --bank .\ocs_bank\data\seed.json
python -m ocs_bank.bank_server --bank .\ocs_bank\data\seed.json --port 18651
```

通过 `--bank` 可以指定其他 JSON 题库。省略时，命令行服务沿用旧版规则，优先读取项目根目录上一级的 `题库.json`，找不到时使用内置题库。图形界面始终使用内置题库。

`--check` 只校验题库，成功返回 0，加载失败返回 1，无需按回车。`--check` 与 `--stop` 不能同时使用，同时指定时返回 2。

按 Ctrl+C 可停止命令行服务。在 Windows 上，也可在另一个终端进入项目根目录，运行 `python -m ocs_bank.bank_server --stop --port 18651`。图形界面请使用“停止服务”按钮。

## 运行测试

在仓库根目录执行以下命令，使用[图形界面](#图形界面)步骤中创建的虚拟环境。窗口测试需要可用的桌面环境。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

| 测试文件 | 覆盖范围 |
| --- | --- |
| [`test_bank.py`](../tests/test_bank.py) | 逐题查询、题干规范化、选项匹配、歧义和 HTTP 请求 |
| [`test_gui.py`](../tests/test_gui.py) | 服务启停、查询统计、配置复制、帮助窗口和退出确认 |
| [`test_paths.py`](../tests/test_paths.py) | 内置题库定位和外部题库的读取优先级 |
| [`test_cli_actions.py`](../tests/test_cli_actions.py)、[`test_cli_check_exit.py`](../tests/test_cli_check_exit.py) | 命令行操作互斥、校验失败的退出码与交互行为 |
| [`test_health_probe.py`](../tests/test_health_probe.py) | 端口占用时对异常健康响应的处理 |
| [`test_check_lifecycle.py`](../tests/test_check_lifecycle.py) | 过期检测结果、外部服务切换、断连和恢复 |
| [`test_stop_retry.py`](../tests/test_stop_retry.py) | 停止服务失败后的重试 |
| [`test_window_bounds.py`](../tests/test_window_bounds.py) | 横屏和竖屏下的主窗口尺寸 |

测试使用临时端口。窗口测试中的复制操作使用模拟剪贴板。若要验证浏览器端的配置，请按[接入 OCS](usage.md#接入-ocs)手动检查。

## 项目结构

| 位置 | 内容 |
| --- | --- |
| [`ocs_bank/`](../ocs_bank/) | 桌面入口、窗口与控件、HTTP 服务 |
| [`ocs_bank/data/`](../ocs_bank/data/) | 内置题库 |
| [`ocs_bank/assets/`](../ocs_bank/assets/) | Windows 应用图标和主窗口背景 |
| [`docs/screenshots/`](screenshots/) | 主窗口预览、高清截图和配置帮助截图 |
| [`docs/validation/`](validation/) | 按版本归档的发布验证记录 |
| [`scripts/`](../scripts/) | Windows 构建脚本、PyInstaller 配置和构建依赖 |
| [`tests/`](../tests/) | HTTP 接口、题库路径与窗口回归测试 |

桌面入口是 [`ocs_bank/__main__.py`](../ocs_bank/__main__.py)，窗口和控件分别位于 [`gui.py`](../ocs_bank/gui.py) 与 [`ui.py`](../ocs_bank/ui.py)。命令行入口、匹配规则和 HTTP 路由位于 [`bank_server.py`](../ocs_bank/bank_server.py)。

需要生成可分发的 EXE 时，参阅 [Windows 打包指南](build.md)。
