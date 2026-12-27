# 国科大工程伦理慕课 OCS 本地题库

为 OCS 提供《工程伦理（玉泉路）》本地题库查询，涵盖 **39 个章节测验、150 道题**。Windows 版双击即可运行，无需安装 Python。

**[下载 Windows x64 单文件版 · v1.2.0][exe]** · [SHA-256 校验文件][sums] · [所有版本][releases]

[![主窗口显示服务状态、题库统计和 OCS 查询地址](docs/screenshots/main.png)](docs/screenshots/main-hd.png)

[查看高清主窗口](docs/screenshots/main-hd.png) · [查看配置与帮助窗口](docs/screenshots/help.png)

## 快速开始

1. 双击下载的 EXE，等窗口显示 **服务运行中**，点击 **检测连接**。
2. 点击 **复制 OCS 配置**，打开 OCS 的 **通用 → 全局设置 → 题库配置**。首次添加时直接粘贴并保存，已有其他题库时请先[合并配置](docs/usage.md#已有其他题库)。
3. 按提示允许 OCS 访问 `127.0.0.1`，在同一台电脑上打开课程习题页，使用 OCS 搜题。题库窗口可以最小化，退出后查询会停止。

已配置 `http://127.0.0.1:18651/search` 的用户可以沿用原配置。题库由个人整理，供学习参考，请结合课程内容核对答案。

## 文档

[使用指南](docs/usage.md) · [常见问题](docs/usage.md#常见问题) · [HTTP 接口](docs/api.md) · [开发与测试](docs/development.md) · [Windows 打包](docs/build.md) · [更新记录](CHANGELOG.md)

本项目独立开发，与 OCS 及课程平台无隶属关系。原创代码采用 [MIT 许可证](LICENSE)，不涵盖课程材料和题目内容。

[exe]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.0/OCS-Local-Question-Bank-v1.2.0-windows-x64.exe
[sums]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.0/SHA256SUMS.txt
[releases]: https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases
