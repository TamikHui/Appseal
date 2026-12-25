<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>掌控 AppImage 應用程式可存取的資源。</strong><br>
  適用於 Linux 的 AppImage 圖形化沙箱管理工具。
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal 是一款用於管理 AppImage 沙箱權限的圖形化工具，理念類似於 [Flatseal](https://github.com/tchx84/Flatseal)。
每個 AppImage 都透過 [bubblewrap](https://github.com/containers/bubblewrap) 啟動，且僅具備您授予的權限。


<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal 應用程式清單與權限設定">
  <img src="screen2.png" width="32%" alt="共用設定與個別應用程式設定">
  <img src="screen3.png" width="32%" alt="Appseal 其他沙箱選項">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">從 FlatPark 安裝</a> · <a href="https://github.com/TamikHui/Appseal/releases">下載最新版本</a></strong>
</p>

## 功能

- 可為每個應用程式個別設定權限，也可在「所有 AppImage」中設定共用預設值。如果某項設定與共用值相同，個別覆寫會自動移除。
- 預設使用獨立的私有家目錄。您也可以個別開放「下載」、「圖片」、「影片」、「音樂」、「文件」資料夾，或整個 `~` 目錄。
- 支援網路、X11/Wayland 通訊端、音訊（PulseAudio/PipeWire）、GPU、KVM、USB 和相機。
- 支援具備 D-Bus 過濾功能的桌面入口：檔案選擇器、外觀（佈景主題）、通知、開啟連結，以及自訂服務名稱。
- 提供系統呼叫過濾器（seccomp）、隔離的 `/tmp`，以及巢狀沙箱選項。
- 設定變更會立即生效。Appseal 會自動維護位於 `~/.local/bin` 的啟動指令碼，以及應用程式選單項目。
- 將 AppImage 移至其他資料夾後，原有設定仍會保留。
- 介面支援 20 種語言，預設使用系統語言（請參閱[語言](#語言)）。
- 自適應視窗：支援寬度至少 360 px 的螢幕，包括手機。窄螢幕上會依序顯示應用程式清單與設定；寬螢幕上則會並排顯示。

## 語言

俄語、巴西葡萄牙語、歐洲葡萄牙語、義大利語、英語、德語、法語、波蘭語、阿拉伯語、烏克蘭語、土耳其語、西班牙語、日語、簡體中文和繁體中文。另有韓語、荷蘭語和越南語。此外也支援瑞典語和芬蘭語。

- **預設：** Appseal 使用系統語言（`LANGUAGE`、`LC_ALL`、`LC_MESSAGES`、`LANG`）。若沒有該語言的翻譯，介面會以英語顯示。
- **手動選擇：**「所有 AppImage」→「共用設定」→「語言」。語言名稱會以該語言本身顯示。變更後需重新啟動 Appseal 才會生效；選擇「跟隨系統」即可恢復自動選擇。
- 阿拉伯語介面採由右至左的閱讀方向。
- `appseal --run` 顯示的訊息已翻譯，`--sync` 的摘要也已翻譯；但 `--sync` 個別錯誤訊息目前尚未翻譯。`--diagnose` 報告，以及 Appseal 在日誌和產生的包裝指令碼中的自身訊息，目前僅提供英語版本。

如需新增或修正翻譯，請參閱 [docs/TRANSLATING.md](docs/TRANSLATING.md)。

## 安裝

支援的 CPU 架構：`x86_64` 和 `aarch64`（ARM64）。主機系統需要安裝 `bubblewrap` 和 `xdg-dbus-proxy`（後者用於支援桌面入口）。

**使用預先建置的套件（最簡單）。** 從 [Releases](https://github.com/TamikHui/Appseal/releases) 頁面下載適合您 CPU 架構的檔案，然後安裝：

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # 一般桌上型電腦與筆記型電腦
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

執行 `uname -m` 可查看您的系統架構。Flatpak 會自動從 Flathub 下載 GNOME 執行環境。若要驗證下載檔案：`sha256sum -c SHA256SUMS --ignore-missing`。

**從原始碼建置：**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # 建置 Flatpak、安裝並啟動（不會執行測試）
```

更多建置資訊請參閱 [docs/BUILDING.md](docs/BUILDING.md)（俄語）。

## 運作方式

Appseal 不會直接啟動應用程式。它會為每個 AppImage 建立一個啟動包裝指令碼（`~/.local/bin/appseal-<name>-<hash>`）和一個 `.desktop` 檔案。指令碼會依據您設定的權限組合 `bwrap` 參數，再啟動 AppImage。設定檔儲存在 `~/.config/appseal/profiles/`。

## 已知限制

- **儲存至來源檔案所在的資料夾。** 使用「入口：檔案選擇器」時，應用程式只能取得您選取的檔案，無法在該檔案旁建立新檔案，因此結果會保留為隱藏的 `.xdp-…` 檔案。對於這類應用程式（例如 compressO），請開啟所需的資料夾（例如「影片」）並關閉檔案選擇器入口；或者在應用程式本身的設定中選擇輸出資料夾。
- **GTK3/WebKitGTK 的深色佈景主題。** 這些應用程式不會從入口讀取色彩配置，因此啟用「入口：外觀」時，Appseal 會透過 `GTK_THEME` 和 `gtk-3.0/settings.ini` 檔案傳遞深色配置。
- 本專案已在 Fedora Atomic 上測試。在其他 Linux 發行版上可能會有不同的行為；歡迎回報問題。
- **「在資料夾中顯示」按鈕。** 應用程式（compressO 以及其他 Tauri/Electron 應用程式）會透過 `org.freedesktop.FileManager1` 請求主機系統醒目標示某個檔案。沙箱預設會封鎖此功能；若要使用，請啟用「檔案管理員：在資料夾中顯示」。檔案管理員視窗會在主機系統上開啟，因此只能透過檔案的實際路徑找到它。如果應用程式將結果儲存在自己的私有家目錄（`~/.local/share/appseal/appdata/<id>`），開啟的位置可能不正確。遇到這種情況時，請從可用資料夾中選擇輸出位置（例如「影片」）。
- **手機。** 我們已透過自動化測試檢查自適應版面（360 px 視窗、面板收合、「返回」按鈕和所有語言），但尚未在實際手機上測試。觸控操作、螢幕鍵盤，以及在 Phosh 中執行等情況仍需在實際裝置上驗證。
- **其他架構。** 系統呼叫過濾器（seccomp）僅針對 `x86_64` 和 `aarch64` 建置。例如，在 `riscv64` 或 32 位元 ARM 系統上，應用程式會在沒有此過濾器的情況下執行：「系統呼叫過濾器」開關不會生效，日誌中也會出現警告。

## Appseal 本身的安全性

為了在主機系統上執行 `bwrap`，Flatpak 版本需要 `--filesystem=home` 和 `--talk-name=org.freedesktop.Flatpak` 權限。這些權限的範圍很廣，因此您需要信任 Appseal 本身，而不只是沙箱中的應用程式。

## 測試

測試主要供開發者使用，一般安裝時不會執行。

```bash
./build.sh test       # 僅執行測試
./build.sh check      # 執行測試，接著建置並安裝
```

整合測試會實際執行 `bwrap` 和 `xdg-dbus-proxy`；若缺少這些程式，相關測試就會略過。本地化和視窗測試需要 `msgfmt`（`gettext` 套件）；檢查翻譯範本還需要 `metainfo.its` 規則（`appstream` 套件）。CI 會在 `x86_64` 和 `aarch64` 架構上執行測試。

## 授權條款

GPL-3.0-or-later，詳見 [LICENSE](LICENSE)。變更紀錄請參閱 [CHANGELOG.md](CHANGELOG.md)（俄語）。
