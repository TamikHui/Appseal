<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Biểu tượng Appseal">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Kiểm soát những gì các ứng dụng AppImage có thể truy cập.</strong><br>
  Trình quản lý sandbox đồ họa cho AppImage trên Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Bản phát hành mới nhất"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Kiểm thử"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Có trên FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="Giấy phép GPL-3.0-or-later"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · **Tiếng Việt** · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal là trình quản lý quyền đồ họa dành cho **các ứng dụng AppImage**. Ứng dụng khởi chạy từng AppImage thông qua [bubblewrap](https://github.com/containers/bubblewrap) với các quyền mà bạn lựa chọn.

Hãy hình dung đây là [Flatseal](https://github.com/tchx84/Flatseal), nhưng dành cho AppImage: Flatseal quản lý quyền của Flatpak, còn Appseal cho phép bạn kiểm soát sandbox riêng cho từng ứng dụng AppImage.

<p align="center">
  <img src="screen1.png" width="32%" alt="Danh sách ứng dụng và thiết lập quyền của Appseal">
  <img src="screen2.png" width="32%" alt="Thiết lập dùng chung và thiết lập riêng cho từng ứng dụng">
  <img src="screen3.png" width="32%" alt="Các tùy chọn sandbox bổ sung">
</p>

## Tải Appseal

- **[Cài đặt từ FlatPark](https://flatpark.org/apps/io.github.tamikhui.Appseal/)** — xem trang ứng dụng trong danh mục.
- **[Tải bản phát hành mới nhất](https://github.com/TamikHui/Appseal/releases)** — các gói Flatpak dựng sẵn cho `x86_64` và `aarch64`.

## Vì sao nên dùng Appseal?

- **Kiểm soát riêng từng ứng dụng.** Thiết lập quyền cho từng AppImage hoặc dùng các giá trị mặc định chung cho tất cả AppImage.
- **Giữ riêng tư thư mục chính.** Chỉ mở những thư mục ứng dụng cần: Tải xuống, Hình ảnh, Video, Nhạc, Tài liệu hoặc toàn bộ thư mục chính.
- **Chọn quyền truy cập thiết bị và môi trường máy tính để bàn.** Quản lý mạng, socket X11/Wayland, âm thanh (PulseAudio/PipeWire), GPU, KVM, USB và camera.
- **Cấu hình cổng thông tin máy tính để bàn.** Kiểm soát trình chọn tệp, giao diện, thông báo, mở liên kết và quyền truy cập dịch vụ D-Bus.
- **Tăng cường cô lập.** Sử dụng bộ lọc lời gọi hệ thống seccomp, thư mục `/tmp` riêng và các sandbox lồng nhau.
- **Áp dụng thay đổi ngay lập tức.** Appseal duy trì các tập lệnh khởi chạy trong `~/.local/bin` và các mục trong menu ứng dụng.
- **Giữ nguyên thiết lập khi di chuyển tệp.** Hồ sơ gắn với ứng dụng chứ không gắn với thư mục hiện tại.
- **Hỗ trợ 20 ngôn ngữ.** Mặc định sử dụng ngôn ngữ của hệ thống.
- **Giao diện thích ứng.** Cửa sổ phù hợp với màn hình rộng từ 360 px, kể cả màn hình hẹp và kích thước tương tự thiết bị di động.

## Cài đặt

Các kiến trúc được hỗ trợ: `x86_64` và `aarch64` (ARM64). Máy chủ cần có `bubblewrap` và `xdg-dbus-proxy` (thành phần sau cần thiết cho cổng thông tin).

### Từ gói dựng sẵn

Tải gói phù hợp với CPU của bạn từ [GitHub Releases](https://github.com/TamikHui/Appseal/releases), sau đó cài đặt:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # PC và máy tính xách tay thông thường
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Chạy `uname -m` để kiểm tra kiến trúc. Flatpak sẽ tự động tải môi trường chạy GNOME từ Flathub. Để xác minh tệp đã tải xuống, chạy:

```bash
sha256sum -c SHA256SUMS --ignore-missing
```

### Từ mã nguồn

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # dựng Flatpak, cài đặt và khởi chạy (không chạy kiểm thử)
```

Xem [docs/BUILDING.md](docs/BUILDING.md) để biết thêm về cách dựng (tài liệu bằng tiếng Nga).

## Cách hoạt động

Appseal không tự khởi chạy ứng dụng. Với mỗi AppImage, chương trình tạo một tập lệnh wrapper (`~/.local/bin/appseal-<name>-<hash>`) và một tệp `.desktop`. Wrapper tạo các đối số cho `bwrap` dựa trên quyền bạn đã cấu hình, sau đó khởi chạy AppImage. Hồ sơ được lưu tại `~/.config/appseal/profiles/`.

## Bảo mật và độ tin cậy

Appseal sử dụng bubblewrap để cô lập các tiến trình AppImage. **Bản thân gói Appseal Flatpak cần các quyền truy cập rộng** — `--filesystem=home` và `--talk-name=org.freedesktop.Flatpak` — để chạy `bwrap` trên máy chủ và quản lý trình khởi chạy cùng hồ sơ.

Các quyền này được cấp cho chính Appseal. Vì vậy, khi cài đặt Appseal, bạn cũng đang tin tưởng Appseal với những quyền đó, bên cạnh việc lựa chọn quyền truy cập cho từng AppImage chạy trong sandbox. Hãy xem lại các quyền và [mã nguồn](https://github.com/TamikHui/Appseal) trước khi cài đặt.

## Ngôn ngữ

Tiếng Nga, tiếng Bồ Đào Nha Brazil, tiếng Bồ Đào Nha châu Âu, tiếng Ý, tiếng Anh, tiếng Đức, tiếng Pháp, tiếng Ba Lan, tiếng Ả Rập, tiếng Ukraina, tiếng Thổ Nhĩ Kỳ, tiếng Tây Ban Nha, tiếng Nhật, tiếng Hàn, tiếng Hà Lan, tiếng Việt, tiếng Trung giản thể và tiếng Trung phồn thể. Tiếng Thụy Điển và tiếng Phần Lan cũng được hỗ trợ.

- **Tự động:** Appseal sử dụng ngôn ngữ hệ thống (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Nếu không có bản dịch cho ngôn ngữ đó, giao diện sẽ hiển thị bằng tiếng Anh.
- **Thủ công:** Tất cả AppImage → Thiết lập dùng chung → Ngôn ngữ. Tên ngôn ngữ được hiển thị bằng chính ngôn ngữ đó. Lựa chọn có hiệu lực sau khi khởi động lại Appseal; chọn “Mặc định hệ thống” để quay lại chế độ tự động.
- Giao diện tiếng Ả Rập được hiển thị từ phải sang trái.
- Các thông báo từ `appseal --run` và phần tóm tắt của `--sync` đã được dịch. Các thông báo lỗi riêng lẻ của `--sync` hiện chưa được dịch. Báo cáo `--diagnose` và thông báo riêng của Appseal trong nhật ký cũng như tập lệnh wrapper được tạo hiện chỉ có tiếng Anh.

Để thêm hoặc chỉnh sửa bản dịch, xem [docs/TRANSLATING.md](docs/TRANSLATING.md).

## Các giới hạn đã biết

- **Lưu cạnh tệp nguồn.** Khi bật “Cổng thông tin: trình chọn tệp”, ứng dụng chỉ nhận được tệp bạn đã chọn và không thể tạo tệp mới bên cạnh. Kết quả sẽ nằm trong một tệp ẩn dạng `.xdp-…`. Với những ứng dụng như compressO, hãy cấp quyền cho thư mục cần thiết, chẳng hạn Video, rồi tắt cổng thông tin trình chọn tệp hoặc chọn thư mục đầu ra trong thiết lập riêng của ứng dụng.
- **Giao diện tối trong GTK3/WebKitGTK.** Các ứng dụng này không đọc bảng màu từ cổng thông tin. Vì vậy, khi bật “Cổng thông tin: giao diện”, Appseal truyền giao diện tối qua `GTK_THEME` và tệp `gtk-3.0/settings.ini`.
- Dự án đã được kiểm thử trên Fedora Atomic. Các bản phân phối khác có thể hoạt động khác; chúng tôi hoan nghênh báo cáo lỗi.
- **Nút “Hiển thị trong thư mục”.** Các ứng dụng như compressO và ứng dụng Tauri/Electron khác yêu cầu máy chủ đánh dấu tệp thông qua `org.freedesktop.FileManager1`. Theo mặc định, thao tác này bị chặn trong sandbox: hãy bật “Trình quản lý tệp: hiển thị trong thư mục”. Cửa sổ trình quản lý tệp mở trên máy chủ nên chỉ có thể tìm tệp bằng đường dẫn thật. Nếu ứng dụng lưu kết quả trong thư mục chính riêng tư (`~/.local/share/appseal/appdata/<id>`), vị trí mở ra có thể không đúng. Trong trường hợp đó, hãy chọn một thư mục đầu ra có sẵn, ví dụ Video.
- **Điện thoại.** Khả năng thích ứng đã được kiểm tra tự động (cửa sổ 360 px, thu gọn các bảng, nút Quay lại và tất cả ngôn ngữ), nhưng chưa được thử trên điện thoại thật. Cần kiểm tra thao tác cảm ứng, bàn phím trên màn hình và việc chạy trong Phosh trên thiết bị thực tế.
- **Kiến trúc khác.** Bộ lọc lời gọi hệ thống (seccomp) chỉ được dựng cho `x86_64` và `aarch64`. Ví dụ trên `riscv64` hoặc ARM 32-bit, ứng dụng chạy mà không có bộ lọc này: công tắc “Bộ lọc lời gọi hệ thống” sẽ không có tác dụng và cảnh báo sẽ xuất hiện trong nhật ký.

## Kiểm thử

Các bài kiểm thử dành cho nhà phát triển và không chạy trong quá trình cài đặt thông thường.

```bash
./build.sh test       # chỉ chạy kiểm thử
./build.sh check      # kiểm thử, sau đó dựng và cài đặt
```

Kiểm thử tích hợp chạy `bwrap` và `xdg-dbus-proxy` thực tế, đồng thời được bỏ qua nếu thiếu các chương trình này. Kiểm thử bản địa hóa và cửa sổ cần `msgfmt` (gói `gettext`); việc kiểm tra mẫu bản dịch cũng cần các quy tắc `metainfo.its` (gói `appstream`). Trong CI, kiểm thử chạy trên `x86_64` và `aarch64`.

## Giấy phép

GPL-3.0-or-later; xem [LICENSE](LICENSE). Các thay đổi được ghi trong [CHANGELOG.md](CHANGELOG.md) (bằng tiếng Nga).
