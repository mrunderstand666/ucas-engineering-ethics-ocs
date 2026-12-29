# 更新记录

## v1.2.1 — 2026-12-29

**升级方式**　退出旧版，下载并运行 [Windows x64 单文件版](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.1/OCS-Local-Question-Bank-v1.2.1-windows-x64.exe)。已有 OCS 配置可以沿用。内置题库与 v1.1.0、v1.2.0 逐字节一致，仍含 39 个章节测验、150 道题，匹配规则不变。

### 服务与窗口

- 修复双窗口状态提示。检测连接时可区分原服务失联、端口被其他程序占用和查询失败。重试识别到原服务后会清除旧错误。
- 服务切换后忽略过期的检测结果。停止失败时保留原实例，允许重试停止。关闭窗口时清理待执行的回调。
- 按屏幕宽度限制竖屏下的主窗口缩放。高缩放时先限制帮助窗口尺寸，再计算打开位置。
- 统一启动和手动检测的健康响应校验，处理响应截断、超时和无效数据。命令行的 `--check` 与 `--stop` 互斥，校验失败时直接返回非零退出码。

### 使用与开发

- [项目首页](README.md)集中展示下载、界面预览和快速开始。详细配置与常见问题见[使用指南](docs/usage.md)，接口参数和匹配规则见 [HTTP 接口](docs/api.md)。
- 主分支将程序、图标和题库集中到 [`ocs_bank/`](ocs_bank/)。在仓库根目录运行 `python -m ocs_bank` 启动窗口，运行 `python -m ocs_bank.bank_server --check` 检查题库。
- 界面截图和发布验证记录移至 [`docs/`](docs/)。测试归入 [`tests/`](tests/)，新增内置题库定位和外部题库优先级测试。
- Windows 构建入口移至 [`scripts/build.ps1`](scripts/build.ps1)，在项目根目录的 `dist/` 下只生成一个 EXE。详见[开发与测试](docs/development.md)和 [Windows 打包指南](docs/build.md)。
- 新增分类反馈表单、[贡献指南](.github/CONTRIBUTING.md)和 PR 模板。
- Windows x64 上使用 Python 3.12 和 3.13 各通过 27 项单元测试。两个 EXE 实例接管端口前后的查询均与旧版题库一致。详见[发布验证记录](docs/validation/v1.2.1.json)和 [PR #28](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/pull/28)。

## v1.2.0 — 2026-12-27

**发布后更新**　v1.2.0 原创代码改用 [MITNC-1.0](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/blob/v1.2.0/LICENSE)。标签指向更新后的源码，构建脚本只生成 EXE。已发布的 Windows 可执行文件保持不变。详见[许可说明](docs/usage.md#许可与反馈)。

- 主窗口采用深蓝色桥梁工程蓝图，集中显示服务状态和启动、停止按钮。
- 统计栏并排显示内置题目、章节测验、查询次数和命中次数。底部状态栏显示最近一次查询的时间与结果。
- 查询地址右侧新增复制图标，可单独复制地址。“复制 OCS 配置”仍会复制完整的 JSON 数组。
- “配置与帮助”移至右上角，集中展示接入步骤和配置内容。
- 沿用 `http://127.0.0.1:18651/search`、原有 OCS 配置和匹配规则。题库仍含 39 个章节测验、150 道题。
- 窗口、HTTP 服务和 Windows EXE 文件属性统一显示版本号。
- 图形界面源码新增 Pillow 依赖和 Tkinter 回归测试。命令行服务继续使用 Python 标准库。
- 命令行服务新增 `--version` 参数，并修正停止服务说明。
- Windows x64 下通过 12 项回归测试，并通过打包后的 EXE 逐题核对 150 道题的返回结果。复制操作在测试中使用模拟剪贴板，未覆盖浏览器端 OCS 的完整课程页面流程。详见 [v1.2.0 发布验证记录](docs/validation/v1.2.0.json)。

## v1.1.0 — 2026-10-21

- 发布 Windows x64 单文件图形界面版本。该版 EXE 为 12,878,854 字节，未做代码签名。
- 内置 39 个章节测验、150 道题以及 Python / Tk 运行组件。
- 增加自动启动、启动／停止服务、配置复制、连接诊断和查询统计。
- 增加帮助窗口、端口冲突提示及退出确认。
- 沿用 `127.0.0.1:18651/search` 和 OCS AnswererWrapper 配置。
- 发布可克隆运行的源码、相对路径构建配置、中文使用说明和独立 HTTP 测试。
- 已验证 EXE 的 150 道题返回及 GUI 生命周期；浏览器 OCS 实际自动搜题全流程未完成验证。

## v1.0.0 — 本地初版

- 命令行 HTTP 题库服务、题干规范化、题型和选项筛选、歧义保护。
- 支持 GET / HEAD、健康检查及 OCS 配置生成。
- 本仓库的首次公开 Release 为 v1.1.0。
