# 贡献指南

感谢你帮助改进国科大工程伦理 OCS 本地题库。发现错题时，填写纠错表单即可。如果已经准备好修改，也可以直接提交 Pull Request（PR）。

## 选择反馈入口

| 遇到的情况 | 建议提供的信息 |
| --- | --- |
| [程序错误反馈](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/issues/new?template=bug_report.yml) | 版本、运行环境、最少复现步骤、实际结果与预期结果 |
| [题目与答案纠错](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/issues/new?template=question_error.yml) | 章节或题目 ID、当前结果、建议更正内容与依据 |
| [功能建议](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/issues/new?template=feature_request.yml) | 使用场景、遇到的困难，以及怎样判断改进有效 |

先查阅[常见问题](../docs/usage.md#常见问题)并搜索[已有反馈](https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/issues?q=is%3Aissue)。如果问题相同，请在原讨论中补充新线索。多道题都查不到时，先点击“检测连接”，再核对 [OCS 接入步骤](../docs/usage.md#接入-ocs)。

**Issue、PR 和附件均公开可见。** 请遮盖姓名、学号及本机用户名，删除 Cookie、登录链接和其他题库的密钥。请勿上传整份试卷或无权公开的课程材料。

## 核对题库

内置题库位于 [`ocs_bank/data/seed.json`](../ocs_bank/data/seed.json)。先按章节和题干找到对应记录，再核对题型和选项。同一题在不同页面上的选项顺序可能不同。

- 更正已有记录时保留题目 `id`。选择题的 `answer` 填选项文字，多选和多空答案用 `#` 分隔。
- 如果匹配到了另一道题，请说明实际命中的是哪一题，并列出两题不同的关键词或选项。详见[匹配规则](../docs/api.md#匹配过程)。
- 修改题量或题型分布时，同步检查 `metadata` 中的统计、[题库测试](../tests/test_bank.py)和[文档中的题量](../docs/api.md#题库内容与匹配规则)。自动测试能核对接口与题库是否一致，答案本身还需要人工核实。

## 修改与验证

从最新的 `main` 创建主题分支。外部贡献者可以先 Fork 仓库，再克隆自己的副本。按[开发与测试指南](../docs/development.md#从源码运行)准备 Python 环境，以下命令在仓库根目录的 PowerShell 中运行。

### 题库或查询逻辑

显式指定内置题库，避免误读外部的 `题库.json`。

```powershell
.\.venv\Scripts\python.exe -m ocs_bank.bank_server --check --bank .\ocs_bank\data\seed.json
.\.venv\Scripts\python.exe -m unittest tests.test_bank tests.test_paths -v
```

### 桌面程序与完整回归

窗口测试需要可用的桌面环境。修改界面时，请在实际使用的显示缩放比例下检查窗口和按钮。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m ocs_bank
```

改动 OCS 配置时，分别记录本机“检测连接”和浏览器实际查询的结果。打包变更请参阅 [Windows 打包指南](../docs/build.md)。只改文档时，检查链接、锚点和相关示例即可。

## 提交 Pull Request

1. 每个 PR 聚焦一个问题，按模块拆分提交。标题写清改动，例如 `fix: 修复选项乱序时的匹配错误` 或 `docs: 补充端口占用排查步骤`。
2. 向本仓库的 `main` 提交 PR，说明改动前后的差异、实际验证结果和未测试的部分。合并后应关闭对应问题时，在描述中写 `Closes #123`，将编号换成实际的 Issue 编号。
3. 提交前检查文件列表，排除虚拟环境、构建产物和本地配置。题库纠错附判断依据，界面改动可附脱敏前后截图。

提交原创代码前，请阅读本项目的 [MITNC-1.0 许可证](../LICENSE) 和[许可范围说明](../docs/usage.md#许可与反馈)。课程材料、题目文本和 OCS 各自适用其原有的使用条件。
