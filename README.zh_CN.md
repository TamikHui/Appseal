<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>控制 AppImage 应用可以访问的资源。</strong><br>
  适用于 Linux 的 AppImage 图形化沙盒管理器。
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **简体中文** · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

一款用于管理 AppImage 沙盒权限的图形化工具，理念类似 [Flatseal](https://github.com/tchx84/Flatseal)。
每个 AppImage 都通过 [bubblewrap](https://github.com/containers/bubblewrap) 启动，并且只能获得您授予的权限。


<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal 应用列表和权限设置">
  <img src="screen2.png" width="32%" alt="共享设置和单个应用设置">
  <img src="screen3.png" width="32%" alt="Appseal 其他沙盒选项">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">从 FlatPark 安装</a> · <a href="https://github.com/TamikHui/Appseal/releases">下载最新版本</a></strong>
</p>

## 功能

- 可为每个应用单独设置权限，也可在“所有 AppImage”中配置共享设置。如果某项设置与共享值相同，对应的单独覆盖项会自动移除。
- 默认使用独立的私有主目录。您也可以分别开放“下载”“图片”“视频”“音乐”“文档”文件夹，或整个 `~` 目录。
- 支持网络、X11/Wayland 套接字、音频（PulseAudio/PipeWire）、GPU、KVM、USB 和摄像头。
- 支持带 D-Bus 过滤的桌面门户：文件选择器、外观（主题）、通知、打开链接，以及自定义服务名称。
- 提供系统调用过滤器（seccomp）、隔离的 `/tmp`，以及嵌套沙盒选项。
- 更改会立即生效。Appseal 会自动维护 `~/.local/bin` 中的启动脚本和应用程序菜单项。
- 将 AppImage 移动到其他文件夹后，原有设置仍会保留。
- 界面支持 20 种语言，默认使用系统语言（请参阅[语言](#语言)）。
- 自适应窗口：支持宽度不小于 360 px 的屏幕，包括手机。在窄屏上，应用列表和设置会依次显示；在宽屏上则并排显示。

## 语言

俄语、巴西葡萄牙语、欧洲葡萄牙语、意大利语、英语、德语、法语、波兰语、阿拉伯语、乌克兰语、土耳其语、西班牙语、日语、简体中文和繁体中文。另有韩语、荷兰语和越南语。此外还支持瑞典语和芬兰语。

- **默认设置：** Appseal 使用系统语言（`LANGUAGE`、`LC_ALL`、`LC_MESSAGES`、`LANG`）。如果没有对应的翻译，界面将显示为英语。
- **手动选择：**“所有 AppImage” → “共享设置” → “语言”。语言名称会以该语言自身的形式显示。更改语言后需要重新启动 Appseal 才会生效；选择“跟随系统”可恢复自动选择。
- 阿拉伯语界面采用从右向左的阅读方向。
- `appseal --run` 输出的消息已翻译，`--sync` 的汇总信息也已翻译；但 `--sync` 的具体错误消息目前尚未翻译。`--diagnose` 报告，以及 Appseal 在日志和生成的包装脚本中输出的自身消息，目前仅提供英语版本。

如需添加或修正翻译，请参阅 [docs/TRANSLATING.md](docs/TRANSLATING.md)。

## 安装

支持的 CPU 架构：`x86_64` 和 `aarch64`（ARM64）。主机系统需要安装 `bubblewrap` 和 `xdg-dbus-proxy`（后者用于支持桌面门户）。

**使用预编译软件包（最简单）。** 从 [Releases](https://github.com/TamikHui/Appseal/releases) 页面下载适合您 CPU 架构的文件，然后安装：

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # 普通台式机和笔记本电脑
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

运行 `uname -m` 可查看您的系统架构。Flatpak 会自动从 Flathub 下载 GNOME 运行时。验证下载文件：`sha256sum -c SHA256SUMS --ignore-missing`。

**从源代码构建：**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # 构建 Flatpak、安装并启动（不会运行测试）
```

有关构建的更多信息，请参阅 [docs/BUILDING.md](docs/BUILDING.md)（俄语）。

## 工作原理

Appseal 本身不会直接启动应用程序。它会为每个 AppImage 创建一个启动包装脚本（`~/.local/bin/appseal-<name>-<hash>`）和一个 `.desktop` 文件。该脚本根据您设置的权限组装 `bwrap` 参数，然后启动 AppImage。配置文件保存在 `~/.config/appseal/profiles/` 中。

## 已知限制

- **保存到源文件所在目录。** 使用“门户：文件选择器”时，应用只能获得您选择的文件，无法在该文件旁边创建新文件，因此结果会保留为隐藏的 `.xdp-…` 文件。对于这类应用（例如 compressO），请开放所需文件夹（如“视频”），并关闭文件选择器门户；也可以在应用自身的设置中选择输出文件夹。
- **GTK3/WebKitGTK 的深色主题。** 这些应用无法从门户读取配色方案。因此，启用“门户：外观”后，Appseal 会通过 `GTK_THEME` 环境变量和 `gtk-3.0/settings.ini` 文件向它们传递深色主题。
- 本项目已在 Fedora Atomic 上进行测试。在其他 Linux 发行版上可能会有差异，欢迎提交问题报告。
- **“在文件夹中显示”按钮。** 应用（compressO 以及其他基于 Tauri/Electron 的应用）会通过 `org.freedesktop.FileManager1` 请求主机文件管理器突出显示某个文件。沙盒默认会阻止此功能；如需使用，请启用“文件管理器：在文件夹中显示”。文件管理器窗口会在主机系统上打开，因此只能通过文件的真实路径找到它。如果应用将结果保存到了自己的私有主目录（`~/.local/share/appseal/appdata/<id>`），打开的位置可能不正确。遇到这种情况时，请从可用文件夹中选择一个输出目录（例如“视频”）。
- **手机。** 我们已通过自动化测试检查自适应布局（360 px 窗口、面板折叠、“返回”按钮和所有语言），但尚未在真实手机上进行测试。触控操作、屏幕键盘以及在 Phosh 中运行等情况仍需在实际设备上验证。
- **其他 CPU 架构。** 系统调用过滤器（seccomp）仅针对 `x86_64` 和 `aarch64` 构建。例如，在 `riscv64` 或 32 位 ARM 系统上，应用会在没有该过滤器的情况下运行：“系统调用过滤器”开关不会生效，并且日志中会显示警告。

## Appseal 自身的安全性

为了在主机系统上运行 `bwrap`，Flatpak 版本需要获得 `--filesystem=home` 和 `--talk-name=org.freedesktop.Flatpak` 权限。这些权限的范围较广，因此您需要信任 Appseal 本身，而不仅仅是沙盒中的应用程序。

## 测试

测试面向开发者，正常安装时不会运行。

```bash
./build.sh test       # 仅运行测试
./build.sh check      # 运行测试，然后构建并安装
```

集成测试会运行真实的 `bwrap` 和 `xdg-dbus-proxy`；如果缺少这些程序，相关测试会被跳过。运行本地化和窗口测试需要 `msgfmt`（`gettext` 软件包）；检查翻译模板还需要 `metainfo.its` 规则（`appstream` 软件包）。CI 会在 `x86_64` 和 `aarch64` 架构上运行测试。

## 许可证

GPL-3.0-or-later，详见 [LICENSE](LICENSE)。更改记录见 [CHANGELOG.md](CHANGELOG.md)（俄语）。
