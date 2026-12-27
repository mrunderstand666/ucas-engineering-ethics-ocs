# 国科大工程伦理慕课 OCS 本地题库

**v1.2.0 · Windows x64**　内置工程伦理（玉泉路）39 个章节测验、150 道题。双击 EXE 即可启动本地服务，供同一台电脑上的 OCS 查询，无需安装 Python。

**[下载 Windows 单文件版][exe]** · [SHA-256 校验文件][sums] · [所有版本][releases] · [更新记录](CHANGELOG.md)

[exe]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.0/OCS-Local-Question-Bank-v1.2.0-windows-x64.exe
[sums]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.0/SHA256SUMS.txt
[releases]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases

[![主窗口显示服务状态、题库统计和 OCS 查询地址](docs/screenshots/main.png)](docs/screenshots/main-hd.png)

[查看高清主窗口](docs/screenshots/main-hd.png) · [查看配置与帮助窗口](docs/screenshots/help.png)

## 目录

- [快速开始](#快速开始)
- [界面功能](#界面功能)
- [接入 OCS](#接入-ocs)
- [题库内容与匹配规则](#题库内容与匹配规则)
- [HTTP 接口](#http-接口)
- [从源码运行](#从源码运行)
- [常见问题](#常见问题)
- [许可与反馈](#许可与反馈)

## 快速开始

1. 下载 [OCS-Local-Question-Bank-v1.2.0-windows-x64.exe][exe]。若[发布页][releases]尚未提供该版本，可直接[从源码运行](#从源码运行)。启动新版前请先退出旧版以释放端口。
2. 双击 EXE，等主窗口显示“服务运行中”。点击“检测连接”可检查本机接口能否返回答案。
3. **首次使用**请点击“复制 OCS 配置”，按[接入步骤](#第一次配置)添加题库。已配置过 `http://127.0.0.1:18651/search` 的用户可以沿用原配置。
4. 使用时可以最小化窗口。点击“停止服务”或确认退出后，OCS 将无法继续查询这份题库。

### 文件校验

下载同一版本的 [SHA256SUMS.txt][sums]，在 EXE 所在目录打开 PowerShell，运行以下命令。

```powershell
Get-FileHash .\OCS-Local-Question-Bank-v1.2.0-windows-x64.exe -Algorithm SHA256
```

将输出的 `Hash` 与校验文件中同名 EXE 对应的值逐位比较，字母大小写不影响结果。此版本的 EXE 未做代码签名。文件大小、校验值和测试范围见 [v1.2.0 发布验证记录](docs/validation/v1.2.0.json)。

## 界面功能

| 位置或操作 | 功能 |
| --- | --- |
| 顶部服务状态 | 启动程序后自动加载题库并监听本机 18651 端口。可以随时停止或重新启动服务 |
| 统计栏 | 并排显示内置题目、章节测验、查询次数和命中次数 |
| 查询地址右侧的复制图标 | 只复制 `http://127.0.0.1:18651/search`，方便单独核对或填写地址 |
| 复制 OCS 配置 | 复制包含地址、请求参数和响应处理方式的完整 JSON 数组，供首次接入使用 |
| 检测连接 | 检查本机服务状态，再发送一道测试题并核对答案 |
| 右上角的“配置与帮助” | 查看接入步骤和完整的 JSON 配置 |
| 底部状态栏 | 显示最近一次查询的时间与结果，以及当前程序版本 |

查询和命中次数只保存在内存中，退出程序后归零。连接检测发出的测试查询也计入统计。

关闭运行中的服务窗口时，程序会请你确认是否退出。若启动时端口已被占用，程序会显示提示，不会关闭其他进程。

## 接入 OCS

### 第一次配置

1. 启动本程序，确认显示“服务运行中”。
2. 点击“复制 OCS 配置”。如需预览内容，打开右上角的[配置与帮助](docs/screenshots/help.png)。
3. 在 OCS 面板进入“通用 → 全局设置 → 题库配置”（不同版本的名称可能略有不同）。
4. 只有本题库时可粘贴完整数组。已有其他题库时，保留原配置，只将下面方括号内的对象追加到原数组中，用逗号分隔各个对象。
5. 保存配置，按 OCS 页面提示完成对本机地址的访问授权，再执行连接检查。

```json
[
  {
    "name": "工程伦理（玉泉路）个人作答题库",
    "homepage": "http://127.0.0.1:18651/",
    "url": "http://127.0.0.1:18651/search",
    "method": "get",
    "contentType": "json",
    "type": "GM_xmlhttpRequest",
    "data": {
      "title": "${title}",
      "type": "${type}",
      "options": "${options}"
    },
    "handler": "return (res) => res.code === 1 ? res.results.map(r => [r.question, r.answer]) : undefined"
  }
]
```

配置采用 OCS 的 AnswererWrapper 结构。`GM_xmlhttpRequest` 用于脚本跨域请求；脚本管理器需要允许访问 `127.0.0.1`。如果出现域名权限提示，请核对目标是本机地址。可参考 [OCS 官方开发文档](https://docs.ocsjs.com/docs/other/api) 中的题库配置和 `@connect` 说明。

OCS 必须与本 EXE 运行在同一台电脑上；另一台电脑访问自己的 `127.0.0.1` 不会连接到本机。服务只监听回环地址，没有对局域网或互联网开放。

### 使用题库

完成配置后，在课程习题页使用 OCS 的搜题功能。本程序提供本地答案查询；网页题目识别、选项匹配与填写由 OCS 处理。

- 使用期间保持本程序显示“服务运行中”。
- 在 OCS 查询结果中查看题库来源及返回答案。
- 可在程序窗口查看查询次数、命中次数和最近查询结果。
- 保存或提交答案前，请核对题目与答案内容，并按需设置 OCS 的提交行为。

## 题库内容与匹配规则

| 题型 | 数量 | 内部类型 |
| --- | ---: | --- |
| 单选题 | 71 | `single` |
| 多选题 | 36 | `multiple` |
| 判断题 | 17 | `judgement` |
| 填空题 | 26 | `completion` |
| 合计 | **150** | |

题库数据保存在 `seed.json`，包含题目、选项、答案和章节信息。题库为个人整理资料，供学习参考，使用时请结合课程内容核对。

匹配策略：

- 对题干进行 Unicode NFKC 规范化，处理开头的题型标签、题号与末尾分值，并忽略非字母数字字符。
- 使用规范化后的题干精确匹配；不做语义检索或模糊猜答。
- 调用方提供有效题型时按题型筛选。
- 提供选项时比较选项文本集合，支持 `A.`、`A、` 等常见前缀和选项乱序。
- `undefined`、`null` 以及未替换的选项占位符按空选项处理，兼容 OCS 的部分请求形式。
- 同题干但题型、选项或答案有歧义时返回未命中，要求提供更多题目信息。
- 多选和多空答案采用 `#` 分隔；选择题返回选项文本，方便 OCS 根据当前顺序匹配。

## HTTP 接口

默认基础地址：`http://127.0.0.1:18651`。接口无账号登录，只供本机只读查询；没有添加、修改或删除题目的 HTTP 入口。

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET / HEAD | `/health` | 服务标识、版本、题量和可查询数量 |
| GET / HEAD | `/`、`/index.html` | 同健康检查 |
| GET / HEAD | `/search` | 题干、题型与选项查询 |
| GET / HEAD | `/ocs-config` | 返回当前端口对应的 OCS 配置数组 |

`HEAD` 返回相应状态码和头部，不返回正文。未知路径返回 404；非本机 Host 请求被拒绝。此限制不等同于身份认证，本机程序仍可访问服务。

### 请求参数

| 参数 | 必需 | 说明 |
| --- | --- | --- |
| `title` | 是 | 完整题干，使用 URL 编码 |
| `type` | 否 | `single` / `multiple` / `judgement` / `completion` |
| `options` | 否 | 换行分隔的完整选项，建议包含选项文本 |

```python
import json
from urllib.parse import urlencode
from urllib.request import ProxyHandler, build_opener

query = urlencode({
    "title": "伦理是处理人与人、人与社会、( )相互关系时应遵循的道理和准则。",
    "type": "single"
})
with build_opener(ProxyHandler({})).open(
    "http://127.0.0.1:18651/search?" + query, timeout=5
) as response:
    print(json.load(response))
```

命中响应示意：

```json
{
  "code": 1,
  "msg": "找到匹配答案",
  "results": [
    {
      "id": "53463",
      "question": "伦理是处理人与人、人与社会、( )相互关系时应遵循的道理和准则。",
      "answer": "人与自然",
      "chapter": "1.1.1",
      "answer_source": "graded_answer"
    }
  ]
}
```

无匹配或题干歧义时，返回 `code: 0` 和空的 `results`，不会凭空生成答案。

## 从源码运行

### 图形界面

以下命令以 Windows x64、Python 3.12 和 PowerShell 为例。Python 需包含 Tkinter 和 Tcl/Tk，`requirements.txt` 会安装界面所需的 `Pillow==12.3.0`。

```powershell
git clone https://github.com/mrunderstand666/ucas-engineering-ethics-ocs.git
Set-Location ucas-engineering-ethics-ocs
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe gui.py
```

### 命令行服务

命令行服务只依赖 Python 标准库。运行前请先关闭占用同一端口的图形界面。

```powershell
python bank_server.py --version
python bank_server.py --check
python bank_server.py --bank .\seed.json --port 18651
```

图形界面使用随源码或 EXE 内置的 `seed.json`。以上命令行参数仅适用于 `bank_server.py`。在 Windows 上，可在另一个终端运行 `python bank_server.py --stop --port 18651` 停止命令行服务。图形界面请使用“停止服务”按钮。

### 测试与打包

在项目根目录执行以下命令。第一条运行 HTTP 和图形界面回归测试，第二条调用构建脚本生成 Windows 单文件版。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
.\build.ps1
```

`build.ps1` 在独立的 `.venv-build` 环境中安装构建依赖，将 EXE 和对应的 `SHA256SUMS.txt` 写入 `dist\`。自行构建的文件请使用同一次构建生成的校验值。

## 常见问题

### OCS 提示连接失败

确认 EXE 显示“服务运行中”，地址是 `http://127.0.0.1:18651/search`，浏览器与 EXE 在同一电脑。先用“检测连接”确认服务，再检查 OCS 的配置是否保存、脚本管理器是否允许访问本机地址。不要把 JSON 中的 `GM_xmlhttpRequest` 随意改成普通 `fetch`。

### 为什么显示“已有题库服务运行”或端口占用？

同一端口只能由一个服务监听。请关闭重复运行的题库窗口后重试。程序不会强制停止其他进程。GUI 固定使用 18651；开发者需要其他端口时可使用命令行服务并同步调整 OCS 配置。

### 为什么有题目但没有返回答案？

题目可能不在这 150 道中；题干有实质性差异；选项缺失、重复或不同；或者同题干存在歧义。服务选择返回未命中，避免把不同题目错误匹配。

### 程序能独立操作课程网站吗？

不能。它只提供本地题库查询服务。网页题目识别、选项匹配、填写、保存或提交由 OCS 及课程平台控制，请在对应软件中核对这些行为。

### 能直接在 EXE 旁边放一个题库文件来更新吗？

当前 GUI 版本始终读取内置数据，不会自动读取旁边的 JSON。修改源码中的 `seed.json` 并重新打包，或者用命令行服务的 `--bank` 指定外部文件。

### 关闭窗口后为什么不能查询？

服务随窗口退出而停止。需要持续查询时请最小化，重启电脑后需再次打开程序。

### 是否支持 macOS / Linux？

当前提供 Windows x64 发行版。

## 许可与反馈

本仓库原创程序代码按 [MIT License](LICENSE) 开源。该许可不授予第三方课程材料、题目文本或 OCS 自身的知识产权；数据使用及再分发应遵守其原有权利和使用条件。本项目是独立的本地服务，与 OCS 官方及课程平台无隶属关系。

问题反馈时请提供软件版本、界面提示和脱敏后的请求示例；不要上传 Cookie、课程登录链接、账号口令或其他题库的密钥。
