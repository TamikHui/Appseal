<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>AppImage アプリがアクセスできる範囲を管理。</strong><br>
  Linux 向け AppImage グラフィカルサンドボックス管理ツール。
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · **日本語** · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal は、[Flatseal](https://github.com/tchx84/Flatseal) のような、AppImage のサンドボックス権限を管理するためのグラフィカルなツールです。
各 AppImage は [bubblewrap](https://github.com/containers/bubblewrap) を通じて起動され、許可した権限だけが与えられます。


<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal のアプリ一覧と権限設定">
  <img src="screen2.png" width="32%" alt="共通設定とアプリごとの設定">
  <img src="screen3.png" width="32%" alt="Appseal の追加サンドボックス設定">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">FlatPark からインストール</a> · <a href="https://github.com/TamikHui/Appseal/releases">最新リリースをダウンロード</a></strong>
</p>

## 機能

- アプリごとの権限設定と、「すべての AppImage」に適用する共通設定に対応しています。個別の値が共通設定と同じになると、その上書き設定は自動的に削除されます。
- 既定ではプライベートなホームフォルダーを使用します。「ダウンロード」「ピクチャ」「ビデオ」「ミュージック」「ドキュメント」、またはホームフォルダー全体（`~`）を個別に公開することもできます。
- ネットワーク、X11/Wayland ソケット、オーディオ（PulseAudio/PipeWire）、GPU、KVM、USB、カメラに対応しています。
- D-Bus フィルター付きのデスクトップポータルに対応しています。ファイル選択、外観（テーマ）、通知、リンクを開く機能、独自のサービス名を利用できます。
- システムコールフィルター（seccomp）、隔離された `/tmp`、入れ子のサンドボックスを利用できます。
- 設定はすぐに反映されます。Appseal が `~/.local/bin` の起動スクリプトとアプリケーションメニューの項目を自動的に管理します。
- AppImage を別のフォルダーに移動しても、設定は保持されます。
- インターフェースは 20 言語に対応し、既定ではシステムの言語を使用します（[言語](#言語)を参照）。
- ウィンドウは画面サイズに合わせて調整され、幅 360 px 以上の画面に対応します。スマートフォンのような狭い画面ではアプリ一覧と設定を順番に表示し、広い画面では横に並べて表示します。

## 言語

ロシア語、ブラジルポルトガル語、ヨーロッパポルトガル語、イタリア語、英語、ドイツ語、フランス語、ポーランド語、アラビア語、ウクライナ語、トルコ語、スペイン語、日本語、簡体字中国語、繁体字中国語。韓国語、オランダ語、ベトナム語にも対応しています。スウェーデン語とフィンランド語にも対応しています。

- **既定の設定：** Appseal はシステムの言語（`LANGUAGE`、`LC_ALL`、`LC_MESSAGES`、`LANG`）を使用します。その言語の翻訳がない場合、インターフェースは英語で表示されます。
- **手動で選択する場合：**「すべての AppImage」→「共通設定」→「言語」から選択します。言語名はそれぞれの言語で表示されます。変更を反映するには Appseal の再起動が必要です。「システムの既定値」を選ぶと自動選択に戻ります。
- アラビア語は右から左へ表示されます。
- `appseal --run` が出力するメッセージと、`--sync` の概要メッセージは翻訳されています。ただし、`--sync` の個別のエラーメッセージはまだ翻訳されていません。`--diagnose` のレポート、およびログや生成されたラッパースクリプトに出力される Appseal 自身のメッセージは、現在英語のみです。

翻訳の追加や修正については、[docs/TRANSLATING.md](docs/TRANSLATING.md) を参照してください。

## インストール

対応 CPU アーキテクチャ：`x86_64` と `aarch64`（ARM64）。ホストシステムには `bubblewrap` と `xdg-dbus-proxy`（ポータルに必要）がインストールされている必要があります。

**ビルド済みパッケージを使う（最も簡単）。** [Releases](https://github.com/TamikHui/Appseal/releases) ページから、お使いの CPU に対応するファイルをダウンロードしてインストールしてください。

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # 一般的なデスクトップ PC とノート PC
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

`uname -m` を実行すると、アーキテクチャを確認できます。GNOME ランタイムは Flatpak が Flathub から自動的にダウンロードします。ダウンロードしたファイルの検証には、次のコマンドを使用してください：`sha256sum -c SHA256SUMS --ignore-missing`。

**ソースからビルドする場合：**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # Flatpak をビルド、インストールして起動（テストは実行しません）
```

ビルドの詳細については、[docs/BUILDING.md](docs/BUILDING.md)（ロシア語）を参照してください。

## 仕組み

Appseal 自体がアプリケーションを直接起動するわけではありません。各 AppImage に対して、起動用のラッパースクリプト（`~/.local/bin/appseal-<name>-<hash>`）と `.desktop` ファイルを作成します。このスクリプトは設定された権限に基づいて `bwrap` の引数を組み立て、AppImage を起動します。プロファイルは `~/.config/appseal/profiles/` に保存されます。

## 既知の制限事項

- **元のファイルと同じフォルダーへの保存。**「ポータル: ファイル選択」を有効にすると、アプリが受け取れるのは選択したファイルだけで、その隣に新しいファイルを作成できません。そのため、結果は非表示の `.xdp-…` ファイルとして残ります。このようなアプリ（compressO など）では、必要なフォルダー（例：「ビデオ」）を有効にしてファイル選択ポータルをオフにするか、アプリ内の設定で出力先フォルダーを選択してください。
- **GTK3/WebKitGTK のダークテーマ。** これらのアプリはポータルから配色を取得しません。そのため「ポータル: 外観」が有効な場合、Appseal は `GTK_THEME` と `gtk-3.0/settings.ini` ファイルを使ってダークテーマを渡します。
- このプロジェクトは Fedora Atomic でテストされています。他のディストリビューションでは動作が異なる場合があります。問題の報告を歓迎します。
- **「フォルダーで表示」ボタン。** アプリ（compressO や、Tauri/Electron ベースのアプリなど）は `org.freedesktop.FileManager1` を通じて、ホスト側のファイルマネージャーにファイルの強調表示を要求します。この機能はサンドボックス内では既定でブロックされています。使うには「ファイルマネージャー: フォルダーで表示」を有効にしてください。ファイルマネージャーはホスト側で開くため、ファイルの実際のパスでしか見つけられません。アプリが結果を専用のプライベートホームフォルダー（`~/.local/share/appseal/appdata/<id>`）に保存した場合、正しくない場所が開くことがあります。その場合は、利用可能なフォルダー（例：「ビデオ」）を出力先に選んでください。
- **スマートフォン。** 360 px のウィンドウ、パネルの折りたたみ、「戻る」ボタン、全言語での表示など、画面サイズへの適応は自動テストで確認していますが、実機のスマートフォンではまだテストしていません。タッチ操作、オンスクリーンキーボード、Phosh での動作は実機での確認が必要です。
- **その他のアーキテクチャ。** システムコールフィルター（seccomp）は `x86_64` と `aarch64` 向けにのみビルドされます。たとえば `riscv64` や 32 ビット ARM では、アプリはフィルターなしで実行されます。「システムコールフィルター」スイッチは機能せず、ログに警告が表示されます。

## Appseal 自体のセキュリティ

ホスト上で `bwrap` を実行するため、Flatpak 版には `--filesystem=home` と `--talk-name=org.freedesktop.Flatpak` の権限が必要です。これらは広範囲のアクセスを許可する権限です。そのため、サンドボックス内のアプリケーションだけでなく、Appseal 自体も信頼する必要があります。

## テスト

テストは開発者向けであり、通常のインストール時には実行されません。

```bash
./build.sh test       # テストのみ実行
./build.sh check      # テストを実行してからビルドとインストール
```

統合テストでは実際の `bwrap` と `xdg-dbus-proxy` を実行します。これらがインストールされていない場合、該当するテストはスキップされます。ローカライズとウィンドウのテストには `msgfmt`（`gettext` パッケージ）が必要です。翻訳テンプレートの検証には `metainfo.its` ルール（`appstream` パッケージ）も必要です。CI では `x86_64` と `aarch64` でテストを実行します。

## ライセンス

GPL-3.0-or-later。[LICENSE](LICENSE) を参照してください。変更履歴は [CHANGELOG.md](CHANGELOG.md)（ロシア語）に記載されています。
