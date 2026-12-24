# DebloatForge · 快速指南

[English](../../README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Polski](README.pl.md) · [日本語](README.ja.md) · [简体中文](README.zh-Hans.md)

> 机器辅助翻译，尚待母语使用者审核。不代表应用界面已经本地化。

本地 Windows 设置审查工具，提供预览计划、桌面界面与 CLI。

**2.0.0 · Windows / Python 3.10+**

[Release ZIP](https://github.com/SeanShaffer88/DebloatForge/releases/download/v2.0.0/DebloatForge-v2.0.0.zip) · [Release notes](https://github.com/SeanShaffer88/DebloatForge/releases/tag/v2.0.0)

- 安装 Python 3.10 或更新版本，解压 ZIP 后运行 python debloatforge.py profiles。python debloatforge.py plan --profile game 仅生成计划。
- 50 项设置中仅七项支持精确应用与撤销，其余只供规划。Apply 需要明确确认，若无法验证所请求的系统还原点则停止。
- 不要同时执行操作或在执行过程中修改相同设置。Undo 会拒绝来自其他电脑或用户的记录，以及后来被修改的值。

[完整英文指南](../../README.md) · [English README](../../README.md) · [MIT](../../LICENSE)
