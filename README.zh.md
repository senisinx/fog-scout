# Fog Scout

[English](README.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md)

Fog Scout 会在对局开始时识别 Dead by Daylight 的地图，并在游戏上方显示对应的报点地图（钟点方位 1–12）。适用于 Windows，免费，无需账号。

**[下载最新版本](https://github.com/senisinx/fog-scout/releases/latest)** · [网站](https://fogforge.app/scout/) · [手册（英文）](docs/MANUAL.md) · [更新内容](HISTORY.zh.md)

> **非官方粉丝工具，使用风险自负。** Fog Scout 与 Behaviour Interactive 或 Epic Games（Easy Anti-Cheat）没有任何关联，也 **未经其认可**。 **不保证不会受到警告或封禁。** 本程序不提供任何担保，也不承担责任；使用条款见 [`LICENSE`](LICENSE)（保留所有权利，[中文译文](installer/terms/terms_zh.txt)）。它读取什么、不做什么，见 [公平游戏](#公平游戏)。

*本文是为方便阅读而提供的译文。如有出入，以 [英文版](README.md) 为准。*

## 功能

- **地图：** 对局开始时出现，回合结束后消失。点击会穿过它直接进入游戏。它认识游戏 14 种语言版本中的地图名称。
- **悬浮窗：** 回合计时器、系统数值、今日回合、音乐等，每个部分都可以关闭、移动和调整大小。CPU 温度、CPU 功耗和 FPS 仅在运行可选程序 HWiNFO 时显示。
- **统计：** 按地图、角色和杀手统计你的回合，数据保存在你的电脑上。
- **计算器：** 技能、道具和附加品如何改变修理和治疗时间，并为空技能格给出建议。
- **录制，现在无需 OBS（新功能，可选）：** Fog Scout 可以自己录制你的对局，不需要其他程序。它随每一局自动开始和停止，把地图名写进文件名，按 `F8` 即可把最后几秒存为片段。画面中只有 DBD 窗口；电脑声音、Discord 和麦克风各有独立音轨。剪切、遮住名称和分享都可以直接在片段编辑器中完成。支持“窗口化全屏”。如果你更喜欢 OBS Studio，也可以继续使用。
- **可选：** 选择服务器区域，连接 Spotify、YouTube 和一项 AI 服务。
- **精简或全部：** 可以让 Fog Scout 只显示地图、地图名称和对局时间，也可以另外开启配装。随时可在“概览”页面顶部切换。

程序支持中文、英语、德语、意大利语、俄语、日语和韩语。

Fog Scout 的开发借助了 AI。一切由人掌控：人也亲自编写代码，并批准每个版本。

## 安装

1. 从 [最新版本](https://github.com/senisinx/fog-scout/releases/latest) 下载 `FogScout-Setup-<版本>.exe`。不要使用“Code” → “Download ZIP”：那样得到的副本不会更新。
2. 运行该文件。安装程序没有签名，因此 Windows SmartScreen 可能会发出警告：“更多信息” → “仍要运行”。请只对从本页面下载的文件这样做；你可以先 [检查下载的文件](SECURITY.md#check-a-download--download-prüfen)。随后 Windows 会请求管理员权限。
3. 接受使用条款。之后 Fog Scout 会启动并进入简短的设置向导。

启动后，Fog Scout 会向 GitHub 查询是否有新版本，只有在你同意时才会安装（设置 → 常规）。

## 第一步

1. 在设置向导中勾选你的游戏语言，选择“精简”或“全部”，并选择地图的显示位置。
2. 在 Dead by Daylight 中将显示模式选择为“窗口化全屏”。
3. 悬浮窗页面上（“精简”时：设置 → 游戏中的地图）的“测试悬浮窗”会立即显示地图。然后直接开始游戏即可。

| 快捷键 | |
|---|---|
| `Ctrl+Alt+M` | 显示/隐藏地图 |
| `Ctrl+Alt+V` | 地图的下一个布局 |
| `Ctrl+Alt+S` | 立即扫描屏幕 |
| `Ctrl+Alt+X` | 地图识别错误：放弃 |
| `Ctrl+Alt+P` | 用鼠标移动悬浮窗 |
| `Ctrl+Alt+R` | 旋转地图 |
| `F8` / `F9` | 设置好录制后：保存片段 / 开始和停止录制 |

所有快捷键都可以在 设置 → 快捷键 中查看和更改。

## 系统要求

- Windows 10 或 11（64 位）；Steam、Epic Games 或 Microsoft Store 版的 Dead by Daylight。
- 显示模式为“窗口化全屏”（推荐）或窗口模式。
- 任意屏幕尺寸，最好不小于 1920×1080；在较大屏幕上以小窗口运行时，悬浮窗默认隐藏。在超宽屏上，地图会显示在游戏旁边的黑边中。

## 常见问题

**我会因此被封禁吗？** 没有人能保证不会。官方没有认可过任何地图悬浮窗，决定权在 BHVR。如果你不想承担这种风险，请不要使用 Fog Scout。

**看不到地图。** 将 DBD 设为“窗口化全屏”，然后点击“测试悬浮窗”。还是看不到？请 [报告问题](#报告问题)。

**地图没有被识别。** 在 设置 → 识别 中检查游戏语言，或在地图页面手动选择地图。

**我的数据在哪里？** 在 `%LOCALAPPDATA%\FogScout` 中（使用 `start.bat` 时在程序文件夹中）。设置 → 常规 → “全部备份（ZIP）…” 可以创建副本。

**如何卸载？** Windows 设置 → 应用。Fog Scout 设置的服务器屏蔽也会一并移除。你的数据会保留，直到你删除上面的文件夹。

## 公平游戏

**它不做什么：** 不向游戏发送任何输入，不访问游戏进程及其内存，也不读取或修改游戏文件。

**它从游戏中读取什么：** 只读取你屏幕上可见的内容、窗口信息以及鼠标指针是否可见。它由此得知地图名称、大厅、回合结束、血点和得分。如果你开启相应功能，还会读取暂停菜单中的配装及其旁边的名字（仅用于对应）以及幸存者的上钩阶段；两者默认关闭。

**根据设置，它还会读取什么：** 特定按键和手柄按钮（默认关闭）、系统数值、正在播放的歌曲、你在 Steam 上的 DBD 截图，以及浏览器保存的对局文件。

**什么可能被视为优势：** Fog Scout 显示的是静态地图和你自己屏幕上出现过的内容，没有任何隐藏信息。但配装、上钩阶段和自动启动的计时器（均默认关闭）在屏幕上停留的时间比游戏中更长。与地图相比，它们更可能被视为优势。

**规则怎么说：** Behaviour 将带来不公平优势的第三方软件列为永久封禁的原因（[Game Bans](https://support.deadbydaylight.com/hc/en-us/articles/45521322753428-Game-Bans)）。据我们所知，地图悬浮窗没有得到官方认可，Fog Scout 也未经认可。决定权在 Behaviour。遵守游戏规则由你自己负责。比赛和联赛有各自的规则。

**服务器区域：** 只有当你选择区域时，Fog Scout 才会修改 Windows 的 hosts 文件，这是对整台电脑生效的设置。Windows 会请求管理员权限；“全部允许”可以撤销修改。我们不知道 BHVR 对此类区域工具有任何表态；[EULA](https://deadbydaylight.com/eula/) 禁止干扰与服务器的连接。这里同样是风险自负。

## 隐私

没有自己的服务器，没有账号，没有遥测，没有广告。你的数据留在你的电脑上。Fog Scout 只在以下情况联网：更新（GitHub）、服务器页面的延迟测试（Amazon），以及你自己开启或启动的连接。详情见 [`PRIVACY.md`](PRIVACY.md)。

如果你录下他人的声音，例如来自 Discord 的声音，通话中的所有人都必须同意。这由你负责。

## 报告问题

- **错误：** [填写表单](https://github.com/senisinx/fog-scout/issues/new?template=bug.yml)，并粘贴“复制诊断信息”（日志页面）得到的文本。
- **建议和反馈：** [使用此表单](https://github.com/senisinx/fog-scout/issues/new?template=idea.yml)，或直接在 [Discussions](https://github.com/senisinx/fog-scout/discussions) 中留言。两者都需要 GitHub 账号。
- **没有 GitHub：** 在 Discord 上联系 `senisin`。
- **调试图片** 可能显示玩家名字。分享之前请先查看。
- **安全问题：** 请私下报告，见 [`SECURITY.md`](SECURITY.md)。

## 从源代码运行

面向开发者；其他人请使用安装程序。准备好 Python 3.12 至 3.14 和 Git，克隆本仓库并运行 `start.bat`。它会建立自己的环境，并跟随 `main` 分支，即已发布的状态。测试：`python -m pytest tests`。

## 许可

Copyright (c) 2026 senisinx。保留所有权利。你可以免费下载 Fog Scout 并供私人使用。复制、修改、再分发或发布本程序或其源代码，需要书面许可。第三方组成部分适用各自的许可证。以 [`LICENSE`](LICENSE) 中的条款为准。

Dead by Daylight 是 Behaviour Interactive 的商标。游戏及其图像归 Behaviour Interactive 所有。

## 致谢与来源

- **报点地图：** 由 **Lethia** 和 **diesermerlin** 制作（[hens333.com/callouts](https://hens333.com/callouts/)），经 Hens 许可使用。该许可仅适用于 Fog Scout；其他用途请询问作者。
- **地图和领域名称** 及其翻译： **Luca Fontanot**，[DBD Map Overlay](https://github.com/LucaFontanot/dbd-map-overlay)，Apache License 2.0，有改动。
- **计算器的数值以及技能、道具、附加品和祭品的图片：** [Dead by Daylight Wiki](https://deadbydaylight.wiki.gg)。只采用了数值，没有采用文字（该维基的文字：CC BY-NC-SA 4.0）。图片是 Behaviour Interactive Inc. 的游戏图像，所有权利归其所有。这些图片没有自由许可证，`LICENSE` 也不涵盖它们。它们作为粉丝内容用于非商业目的，权利人提出要求时将予以移除。

所有组成部分和许可证：[`THIRD_PARTY.md`](THIRD_PARTY.md)。
