# 使用指南

[项目首页](../README.md) · [下载 Windows x64 版][exe] · [文件校验](#文件校验) · [常见问题](#常见问题)

## 启动与连接

1. 先退出旧版，再双击下载的 EXE。当前提供 Windows x64 单文件版，无需安装 Python。
2. 等待[主窗口](screenshots/main-hd.png)显示“服务运行中”，点击“检测连接”。程序会检查本机服务并查询一道测试题。
3. 首次使用时，按下方步骤接入 OCS。已配置 `http://127.0.0.1:18651/search` 的用户可继续使用原配置。

“检测连接”只检查题库服务。要确认 OCS 已接入，请在课程习题页发起一次查询，查看 OCS 返回的题库来源和主窗口底部的查询结果。

## 接入 OCS

### 第一次配置

1. 让浏览器和题库程序在同一台电脑上运行。
2. 点击主窗口的“复制 OCS 配置”。可以在右上角的[配置与帮助](screenshots/help.png)中预览内容。
3. 打开 OCS 的“通用 → 全局设置 → 题库配置”。不同版本的菜单名称可能略有差异。
4. 如果只使用本题库，粘贴完整配置并保存。如果已经添加了其他题库，请先[合并配置](#已有其他题库)。
5. 根据脚本管理器的提示，确认目标地址为 `127.0.0.1` 后允许访问，在 OCS 中检查连接。

### 已有其他题库

先备份现有配置。保留原数组及其中的题库，从复制的内容中取出最外层 `[` 和 `]` 之间的完整对象（包括首尾的 `{` 和 `}`）。在原数组的最后一个对象后加一个英文逗号，再粘贴新对象，最后保留原来的 `]`。

如果数组中已有相同的查询地址，直接沿用或更新该条配置即可，避免重复添加。

### 默认配置

以下配置与默认端口下“复制 OCS 配置”的内容一致。只复制查询地址时，请使用地址栏右侧的复制图标。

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

配置使用 OCS 的 AnswererWrapper 结构。跨域查询通过 `GM_xmlhttpRequest` 发起，脚本管理器需要允许访问 `127.0.0.1`。有关 `@connect` 的说明，见 [OCS 官方开发文档](https://docs.ocsjs.com/docs/other/api)。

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

使用期间可最小化主窗口。题库负责按题干查询，网页上的题目识别、选项匹配与填写由 OCS 处理。请按需设置 OCS 的提交行为，保存或提交前核对答案。

## 文件校验

下载同一版本的 [SHA256SUMS.txt][sums]，在 EXE 所在目录打开 PowerShell，运行以下命令。

```powershell
Get-FileHash .\OCS-Local-Question-Bank-v1.2.0-windows-x64.exe -Algorithm SHA256
```

将输出的 `Hash` 与校验文件中同名 EXE 对应的值逐位比较，字母大小写不影响结果。此版本的 EXE 未做代码签名。文件大小、校验值和测试范围见 [v1.2.0 发布验证记录](validation/v1.2.0.json)。

## 常见问题

### OCS 提示连接失败

先在主窗口点击“检测连接”。如果本机测试通过，请检查 OCS 中的查询地址是否为 `http://127.0.0.1:18651/search`、配置是否已保存，以及脚本管理器是否允许访问 `127.0.0.1`。保留配置中的 `GM_xmlhttpRequest`，不要改成普通 `fetch`。

### 为什么显示“已有题库服务运行”或端口占用？

图形界面固定使用 `18651` 端口。请先退出旧版或占用该端口的程序，再点击“重试启动”。开发者可为[命令行服务](development.md#命令行服务)指定其他端口，并同步修改 OCS 配置。

### 为什么有题目但没有返回答案？

先查看[题库范围与匹配规则](api.md#题库内容与匹配规则)。题目未收录、题干有差异、选项不一致，或同题干对应不同答案时，都可能查不到结果。

### 程序能独立操作课程网站吗？

程序仅提供本地查询。网页题目识别、选项匹配、填写、保存或提交由 OCS 及课程平台处理。

### 能直接在 EXE 旁边放一个题库文件来更新吗？

图形界面始终读取内置数据。要更新 EXE 中的题库，请修改 [`ocs_bank/data/seed.json`](../ocs_bank/data/seed.json) 并[重新打包](build.md)。也可在[命令行服务](development.md#命令行服务)中通过 `--bank` 指定外部文件。

### 关闭窗口后为什么不能查询？

确认退出或点击“停止服务”后，本机服务会停止。需要继续查询时请最小化窗口，重启电脑后重新打开程序。

### 是否支持 macOS 或 Linux？

目前仅提供 Windows x64 发行版。

## 许可与反馈

主分支的原创程序代码采用 [MITNC-1.0（MIT + NO CLAUDE）](../LICENSE)。第 2 条将 Anthropic 及条款所列的相关方排除在授权范围外。再分发时须保留版权声明、许可声明和第 2 条的限制。

已发布的 [v1.1.0](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/blob/v1.1.0/LICENSE) 和 [v1.2.0](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/blob/v1.2.0/LICENSE) 的原创程序代码仍采用 MIT 许可证。

课程材料、题目文本和 OCS 本身的使用及再分发应遵守各自的权利和使用条件。本项目与 OCS 及课程平台无隶属关系。

[反馈问题](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/issues)时，请提供软件版本、界面提示和脱敏后的复现步骤。请勿上传 Cookie、课程登录链接、账号口令或其他题库的密钥。

[exe]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.0/OCS-Local-Question-Bank-v1.2.0-windows-x64.exe
[sums]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.0/SHA256SUMS.txt
