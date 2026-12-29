<h1 align="center">国科大工程伦理 · OCS 本地题库</h1>

<p align="center">
  <a href="https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/latest"><img alt="最新正式版" src="https://img.shields.io/github/v/release/mrunderstand666/ucas-engineering-ethics-ocs?display_name=tag&amp;style=flat-square&amp;label=release&amp;labelColor=253654&amp;color=245BDB&amp;cacheSeconds=300"></a>
  <a href="https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases" title="所有版本的发布附件累计下载次数"><img alt="发布附件累计下载量" src="https://flat.badgen.net/github/assets-dl/mrunderstand666/ucas-engineering-ethics-ocs/total?color=2857A0&amp;labelColor=253654"></a>
  <a href="#快速开始"><img alt="支持平台 Windows x64" src="https://flat.badgen.net/badge/platform/Windows%20x64/345A9B?labelColor=253654"></a>
  <a href="LICENSE" title="主分支原创代码 · MIT + NO CLAUDE"><img alt="MITNC-1.0 许可证" src="https://flat.badgen.net/badge/license/MITNC-1.0/536580?labelColor=253654"></a>
</p>

<p align="center">
  为《工程伦理（玉泉路）》慕课提供本地查询，涵盖 <strong>39 个章节测验</strong>、<strong>150 道题</strong>。<br>
  Windows 单文件版，双击运行，无需安装 Python。
</p>

<p align="center">
  <a href="https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/download/v1.2.1/OCS-Local-Question-Bank-v1.2.1-windows-x64.exe"><img src="docs/assets/download-windows.svg" width="222" alt="下载最新版 Windows x64 单文件版"></a>
</p>

<p align="center">
  <a href="https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases/latest">最新版本</a>　·　<a href="https://github.com/mrunderstand666/ucas-engineering-ethics-ocs/releases">所有版本</a>　·　<a href="CHANGELOG.md">更新记录</a>
</p>

<p align="center">
  <a href="docs/screenshots/main-hd.png"><img src="docs/screenshots/main-hd.png" width="724" alt="主窗口显示本地服务状态、题库统计和 OCS 查询地址"></a><br>
  <a href="docs/screenshots/main-hd.png">高清主窗口</a>　·　<a href="docs/screenshots/help.png">配置与帮助</a>
</p>

## 快速开始

1. **启动题库**　双击 EXE，等窗口显示“服务运行中”，点击“检测连接”。
2. **接入 OCS**　点击“复制 OCS 配置”，打开 OCS 的“通用 → 全局设置 → 题库配置”。首次添加时直接粘贴并保存，已有其他题库时请先[合并配置](docs/usage.md#已有其他题库)。
3. **查询题目**　按提示允许 OCS 访问 `127.0.0.1`，在同一台电脑上打开课程习题页，使用 OCS 搜题。可最小化题库窗口，退出后查询会停止。

已配置 `http://127.0.0.1:18651/search` 的用户可以沿用原配置。题库由个人整理，供学习参考，请结合课程内容核对答案。

## 文档

[使用指南](docs/usage.md) · [常见问题](docs/usage.md#常见问题) · [HTTP 接口](docs/api.md) · [开发与测试](docs/development.md) · [Windows 打包](docs/build.md)

本项目独立开发，与 OCS 及课程平台无隶属关系。主分支、v1.2.1 和 v1.2.0 的原创代码采用 [MITNC-1.0](LICENSE)，[v1.1.0](docs/usage.md#许可与反馈) 仍采用 MIT。许可范围不涵盖课程材料和题目内容。
