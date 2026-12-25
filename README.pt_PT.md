<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Ícone do Appseal">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Controle aquilo a que as suas aplicações AppImage podem aceder.</strong><br>
  Gestor gráfico de ambientes isolados para AppImage em Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · **Português (Portugal)** · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Um gestor gráfico de ambientes isolados (sandbox) para AppImage, inspirado no [Flatseal](https://github.com/tchx84/Flatseal).
Cada AppImage é iniciado através do [bubblewrap](https://github.com/containers/bubblewrap) com as permissões que conceder.


<p align="center">
  <img src="screen1.png" width="32%" alt="Lista de aplicações e permissões do Appseal">
  <img src="screen2.png" width="32%" alt="Definições partilhadas e por aplicação">
  <img src="screen3.png" width="32%" alt="Opções adicionais de sandbox do Appseal">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">Instalar através do FlatPark</a> · <a href="https://github.com/TamikHui/Appseal/releases">Transferir a versão mais recente</a></strong>
</p>

## Funcionalidades

- Permissões por aplicação e definições partilhadas em «Todos os AppImages». Se um valor for igual ao partilhado, a substituição é removida automaticamente.
- Pasta pessoal privada por predefinição. Pode conceder acesso separadamente a Transferências, Imagens, Vídeos, Música, Documentos ou a toda a pasta `~`.
- Rede, sockets X11/Wayland, áudio (PulseAudio/PipeWire), GPU, KVM, USB e câmaras.
- Portais com filtragem D-Bus: seleção de ficheiros, aspeto (tema), notificações, abertura de ligações e nomes dos seus próprios serviços.
- Filtro de chamadas de sistema (seccomp), `/tmp` isolada e escolha de sandboxes aninhadas.
- As alterações são aplicadas de imediato. O Appseal mantém atualizado o script de arranque em `~/.local/bin` e a entrada no menu de aplicações.
- As definições são mantidas quando move um AppImage para outra pasta.
- Interface em 20 idiomas; por predefinição, é utilizado o idioma do sistema (consulte [Idiomas](#idiomas)).
- Janela adaptável: funciona em ecrãs com pelo menos 360 px de largura, incluindo telemóveis. Em ecrãs estreitos, a lista de aplicações e as definições são apresentadas uma de cada vez; em ecrãs largos, lado a lado.

## Idiomas

Russo, português do Brasil, português de Portugal, italiano, inglês, alemão, francês, polaco, árabe, ucraniano, turco, espanhol, japonês, chinês simplificado e chinês tradicional. Coreano, neerlandês e vietnamita também estão disponíveis. O sueco e o finlandês também estão disponíveis.

- **Predefinição:** o Appseal utiliza o idioma do sistema (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Se não existir tradução para esse idioma, a interface é apresentada em inglês.
- **Escolha manual:** Todos os AppImages → Definições partilhadas → Idioma. Os nomes dos idiomas são apresentados no próprio idioma. A escolha produz efeito após reiniciar o Appseal; «Predefinição do sistema» repõe a seleção automática.
- O árabe é apresentado da direita para a esquerda.
- As mensagens apresentadas por `appseal --run` são traduzidas, tal como o resumo de `--sync`; as mensagens de erro individuais de `--sync` ainda não estão traduzidas. O relatório `--diagnose` e as mensagens do próprio Appseal nos registos e nos scripts wrapper gerados estão atualmente apenas em inglês.

Para adicionar ou corrigir uma tradução, consulte [docs/TRANSLATING.md](docs/TRANSLATING.md) (em russo, com um resumo em inglês).

## Instalação

Arquiteturas suportadas: `x86_64` e `aarch64` (ARM64). O sistema anfitrião necessita de `bubblewrap` e `xdg-dbus-proxy` (necessário para os portais).

**A partir de um pacote pré-compilado (mais simples).** Transfira o ficheiro correspondente à sua arquitetura na página [Releases](https://github.com/TamikHui/Appseal/releases) e instale-o:

```bash
flatpak install --user ./appseal-<versão>-x86_64.flatpak    # PCs e portáteis
flatpak install --user ./appseal-<versão>-aarch64.flatpak   # ARM64
```

Execute `uname -m` para verificar a arquitetura. O Flatpak transfere automaticamente o runtime GNOME do Flathub. Para verificar a transferência: `sha256sum -c SHA256SUMS --ignore-missing`.

**A partir do código-fonte:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # compila o Flatpak, instala-o e inicia-o (os testes não são executados)
```

Mais informações sobre a compilação: [docs/BUILDING.md](docs/BUILDING.md) (em russo).

## Como funciona

O Appseal não inicia diretamente as aplicações. Para cada AppImage, cria um script wrapper (`~/.local/bin/appseal-<nome>-<hash>`) e um ficheiro `.desktop`. O script constrói os argumentos do `bwrap` a partir das permissões e inicia o AppImage. Os perfis são guardados em `~/.config/appseal/profiles/`.

## Limitações conhecidas

- **Guardar junto ao ficheiro de origem.** Com «Portal: seleção de ficheiros», a aplicação recebe apenas o ficheiro selecionado e não consegue criar outro ficheiro ao lado; o resultado fica como um ficheiro oculto `.xdp-…`. Nestas aplicações (por exemplo, compressO), ative a pasta necessária, como Vídeos, e desative o portal de seleção de ficheiros, ou escolha uma pasta de destino nas definições da própria aplicação.
- **Tema escuro em GTK3/WebKitGTK.** Estas aplicações não leem o esquema de cores do portal; por isso, quando «Portal: aspeto» está ativo, o Appseal aplica o tema escuro através de `GTK_THEME` e do ficheiro `gtk-3.0/settings.ini`.
- O projeto foi testado no Fedora Atomic. Noutras distribuições, o comportamento pode ser diferente; são bem-vindos os relatos de erros.
- **Botão «Mostrar na pasta».** As aplicações (compressO e outras aplicações Tauri/Electron) pedem ao sistema para realçar um ficheiro através de `org.freedesktop.FileManager1`. Esta função está bloqueada na sandbox por predefinição: ative «Gestor de ficheiros: mostrar na pasta». A janela do gestor de ficheiros abre no sistema anfitrião, pelo que só consegue localizar o ficheiro através do caminho real. Se a aplicação guardar o resultado na sua pasta pessoal privada (`~/.local/share/appseal/appdata/<id>`), será aberta a localização errada. Nestes casos, escolha uma das pastas de destino disponíveis (por exemplo, Vídeos).
- **Telemóveis.** A adaptação foi verificada automaticamente (janela de 360 px, painéis recolhíveis, botão Voltar e todos os idiomas), mas ainda não foi testada num telemóvel real. A interação tátil, o teclado no ecrã e a execução no Phosh devem ser testados num dispositivo.
- **Outras arquiteturas.** O filtro de chamadas de sistema (seccomp) é compilado apenas para `x86_64` e `aarch64`. Em `riscv64` ou ARM de 32 bits, por exemplo, as aplicações são executadas sem esse filtro: a opção «Filtro de chamadas de sistema» não tem efeito e é apresentado um aviso no registo.

## Segurança do próprio Appseal

Para executar o `bwrap` no sistema anfitrião, a versão Flatpak necessita de `--filesystem=home` e `--talk-name=org.freedesktop.Flatpak`. São permissões abrangentes, e o utilizador confia essas permissões ao próprio Appseal, não apenas às aplicações dentro da sandbox.

## Testes

Os testes destinam-se aos programadores e não são executados durante uma instalação normal.

```bash
./build.sh test       # apenas os testes
./build.sh check      # testes, seguidos da compilação e instalação
```

Os testes de integração executam o `bwrap` e o `xdg-dbus-proxy` reais e são ignorados se estes não estiverem disponíveis. Os testes de localização e da janela necessitam de `msgfmt` (pacote `gettext`); a verificação do modelo de traduções também necessita das regras `metainfo.its` (pacote `appstream`). No CI, os testes são executados em `x86_64` e `aarch64`.

## Licença

GPL-3.0-or-later; consulte [LICENSE](LICENSE). As alterações estão listadas em [CHANGELOG.md](CHANGELOG.md) (em russo).
