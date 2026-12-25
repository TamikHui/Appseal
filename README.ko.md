<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal 아이콘">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>AppImage가 무엇에 접근할 수 있는지 직접 제어하세요.</strong><br>
  Linux용 AppImage 그래픽 샌드박스 관리자입니다.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="최신 릴리스"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="테스트"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="FlatPark에서 받기"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later 라이선스"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · **한국어** · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal은 **AppImage 애플리케이션**의 권한을 관리하는 그래픽 도구입니다. 선택한 권한에 따라 각 AppImage를 [bubblewrap](https://github.com/containers/bubblewrap)을 통해 실행합니다.

[Flatseal](https://github.com/tchx84/Flatseal)의 AppImage 버전이라고 생각하면 됩니다. Flatseal이 Flatpak 권한을 관리한다면, Appseal은 AppImage마다 샌드박스 접근 권한을 따로 제어합니다.

<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal 애플리케이션 목록과 권한 설정">
  <img src="screen2.png" width="32%" alt="공통 설정과 앱별 설정">
  <img src="screen3.png" width="32%" alt="추가 샌드박스 옵션">
</p>

## Appseal 받기

- **[FlatPark에서 설치](https://flatpark.org/apps/io.github.tamikhui.Appseal/)** — 앱 카탈로그 페이지를 엽니다.
- **[최신 릴리스 다운로드](https://github.com/TamikHui/Appseal/releases)** — `x86_64` 및 `aarch64`용 사전 빌드 Flatpak 패키지입니다.

## Appseal을 사용하는 이유

- **앱마다 권한을 따로 제어합니다.** 각 AppImage의 권한을 개별 설정하거나 모든 AppImage에 공통 기본값을 적용할 수 있습니다.
- **홈 폴더를 보호합니다.** 다운로드, 사진, 동영상, 음악, 문서 폴더 또는 홈 폴더 전체 중 앱에 필요한 항목만 엽니다.
- **장치와 데스크톱 접근을 선택합니다.** 네트워크, X11/Wayland 소켓, 오디오(PulseAudio/PipeWire), GPU, KVM, USB 및 카메라를 관리합니다.
- **데스크톱 포털을 설정합니다.** 파일 선택기, 모양, 알림, 링크 열기 및 D-Bus 서비스 접근을 제어합니다.
- **격리를 강화합니다.** seccomp 시스템 호출 필터, 격리된 `/tmp`, 중첩 샌드박스를 사용할 수 있습니다.
- **변경 사항이 즉시 적용됩니다.** Appseal은 `~/.local/bin`의 실행 스크립트와 애플리케이션 메뉴 항목을 최신 상태로 유지합니다.
- **파일을 옮겨도 설정이 유지됩니다.** 프로필은 현재 폴더가 아니라 애플리케이션에 연결됩니다.
- **20개 언어를 지원합니다.** 기본적으로 시스템 언어를 사용합니다.
- **화면 크기에 맞춰 표시됩니다.** 360 px 너비의 좁은 화면과 모바일 크기 화면에도 창이 맞춰집니다.

## 설치

지원 아키텍처는 `x86_64` 및 `aarch64`(ARM64)입니다. 호스트에는 `bubblewrap`과 `xdg-dbus-proxy`(포털에 필요)가 설치되어 있어야 합니다.

### 사전 빌드 패키지로 설치

[GitHub Releases](https://github.com/TamikHui/Appseal/releases)에서 CPU에 맞는 패키지를 다운로드한 다음 설치합니다.

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # 일반 PC 및 노트북
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

`uname -m`으로 아키텍처를 확인할 수 있습니다. Flatpak은 GNOME 런타임을 Flathub에서 자동으로 다운로드합니다. 다운로드 파일을 확인하려면 다음 명령을 실행하세요.

```bash
sha256sum -c SHA256SUMS --ignore-missing
```

### 소스에서 설치

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # Flatpak 빌드, 설치 및 실행(테스트는 실행하지 않음)
```

빌드 방법은 [docs/BUILDING.md](docs/BUILDING.md)를 참고하세요(러시아어).

## 작동 방식

Appseal이 애플리케이션을 직접 실행하지는 않습니다. 각 AppImage에 대해 래퍼 스크립트(`~/.local/bin/appseal-<name>-<hash>`)와 `.desktop` 파일을 만듭니다. 래퍼는 설정된 권한에 따라 `bwrap` 인수를 구성한 다음 AppImage를 시작합니다. 프로필은 `~/.config/appseal/profiles/`에 저장됩니다.

## 보안 및 신뢰

Appseal은 bubblewrap으로 AppImage 프로세스를 격리합니다. **Appseal Flatpak 패키지 자체에는 광범위한 권한이 필요합니다.** 호스트에서 `bwrap`을 실행하고 실행기와 프로필을 관리하기 위해 `--filesystem=home` 및 `--talk-name=org.freedesktop.Flatpak` 권한을 사용합니다.

이 권한은 Appseal 자체에 부여됩니다. 따라서 Appseal을 설치하면 샌드박스 안의 각 AppImage에 부여하는 권한과 별개로 Appseal에도 해당 권한을 신뢰하고 맡기게 됩니다. 설치하기 전에 권한과 [소스 코드](https://github.com/TamikHui/Appseal)를 확인하세요.

## 언어

러시아어, 브라질 포르투갈어, 유럽 포르투갈어, 이탈리아어, 영어, 독일어, 프랑스어, 폴란드어, 아랍어, 우크라이나어, 터키어, 스페인어, 일본어, 한국어, 네덜란드어, 베트남어, 중국어 간체 및 중국어 번체를 지원합니다. 스웨덴어와 핀란드어도 지원합니다.

- **자동 선택:** Appseal은 시스템 언어(`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`)를 사용합니다. 해당 언어의 번역이 없으면 인터페이스는 영어로 표시됩니다.
- **수동 선택:** 모든 AppImage → 공통 설정 → 언어. 언어 이름은 해당 언어로 표시됩니다. 선택한 언어는 Appseal을 다시 시작한 후 적용되며, “시스템 기본값”을 선택하면 자동 선택으로 돌아갑니다.
- 아랍어 인터페이스는 오른쪽에서 왼쪽으로 표시됩니다.
- `appseal --run`의 메시지와 `--sync` 요약은 번역됩니다. 개별 `--sync` 오류 메시지는 아직 번역되지 않았습니다. `--diagnose` 보고서와 로그 및 생성된 래퍼 스크립트에 기록되는 Appseal 자체 메시지는 현재 영어로만 제공됩니다.

번역을 추가하거나 수정하려면 [docs/TRANSLATING.md](docs/TRANSLATING.md)를 참고하세요.

## 알려진 제한 사항

- **원본 파일 옆에 저장하기.** “포털: 파일 선택기”를 사용하면 애플리케이션은 선택한 파일만 받으므로 그 옆에 새 파일을 만들 수 없습니다. 결과는 숨겨진 `.xdp-…` 파일로 남습니다. compressO와 같은 앱에서는 동영상 등의 필요한 폴더를 허용하고 파일 선택기 포털을 끄거나, 앱 설정에서 출력 폴더를 지정하세요.
- **GTK3/WebKitGTK의 어두운 테마.** 이러한 앱은 포털에서 색 구성표를 읽지 않습니다. “포털: 모양”을 켜면 Appseal은 `GTK_THEME`와 `gtk-3.0/settings.ini`를 통해 어두운 테마를 전달합니다.
- 프로젝트는 Fedora Atomic에서 테스트되었습니다. 다른 배포판에서는 다르게 동작할 수 있으며 버그 보고를 환영합니다.
- **“폴더에서 표시” 버튼.** compressO 및 다른 Tauri/Electron 앱은 `org.freedesktop.FileManager1`을 통해 호스트 파일 관리자에 파일 강조 표시를 요청합니다. 샌드박스에서는 기본적으로 차단되므로 “파일 관리자: 폴더에서 표시”를 켜세요. 파일이 앱의 비공개 홈(`~/.local/share/appseal/appdata/<id>`)에 저장된 경우 호스트 파일 관리자는 실제 경로만 찾을 수 있으므로 잘못된 위치가 열릴 수 있습니다. 이때는 동영상 등의 사용 가능한 출력 폴더를 선택하세요.
- **휴대전화.** 360 px 창, 패널 접기, 뒤로 버튼 및 모든 언어에서의 적응형 레이아웃을 자동으로 확인했지만 실제 휴대전화에서는 테스트하지 않았습니다. 터치 입력, 화면 키보드 및 Phosh 실행은 실제 장치에서 확인해야 합니다.
- **기타 아키텍처.** 시스템 호출 필터(seccomp)는 `x86_64` 및 `aarch64`용으로만 빌드됩니다. 예를 들어 `riscv64` 또는 32비트 ARM에서는 이 필터 없이 애플리케이션이 실행되며, “시스템 호출 필터” 스위치는 아무 효과가 없고 로그에 경고가 표시됩니다.

## 테스트

테스트는 개발자용이며 일반 설치 과정에서는 실행되지 않습니다.

```bash
./build.sh test       # 테스트만 실행
./build.sh check      # 테스트 후 빌드 및 설치
```

통합 테스트는 실제 `bwrap` 및 `xdg-dbus-proxy`를 사용하며, 해당 프로그램이 없으면 건너뜁니다. 현지화 및 창 테스트에는 `msgfmt`(`gettext` 패키지)가 필요합니다. 번역 템플릿 검사에는 `metainfo.its` 규칙(`appstream` 패키지)도 필요합니다. CI에서는 `x86_64` 및 `aarch64`에서 테스트를 실행합니다.

## 라이선스

GPL-3.0-or-later. 자세한 내용은 [LICENSE](LICENSE)를 참고하세요. 변경 사항은 [CHANGELOG.md](CHANGELOG.md)에 기록됩니다(러시아어).
