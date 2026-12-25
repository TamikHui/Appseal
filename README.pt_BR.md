<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Controle o que seus AppImages podem acessar.</strong><br>
  Gerenciador gráfico de sandbox para AppImage no Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · **Português (Brasil)** · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Um gerenciador gráfico de sandbox para AppImage, no espírito do [Flatseal](https://github.com/tchx84/Flatseal).
Cada AppImage é iniciado pelo [bubblewrap](https://github.com/containers/bubblewrap) com exatamente as permissões que você concedeu.


<p align="center">
  <img src="screen1.png" width="32%" alt="Lista de aplicativos e permissões do Appseal">
  <img src="screen2.png" width="32%" alt="Configurações compartilhadas e por aplicativo">
  <img src="screen3.png" width="32%" alt="Opções adicionais de sandbox do Appseal">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">Instalar pelo FlatPark</a> · <a href="https://github.com/TamikHui/Appseal/releases">Baixar a versão mais recente</a></strong>
</p>

## Recursos

- Permissões por aplicativo e configurações compartilhadas em «Todos os AppImages». Se um valor coincide com o compartilhado, a substituição é removida automaticamente.
- Pasta pessoal privada por padrão. Você pode abrir separadamente Downloads, Imagens, Vídeos, Música, Documentos ou todo o `~`.
- Rede, sockets X11/Wayland, áudio (PulseAudio/PipeWire), GPU, KVM, USB, câmeras.
- Portais com filtragem de D-Bus: seletor de arquivos, aparência (tema), notificações, abertura de links e nomes de serviço próprios.
- Filtro de chamadas de sistema (seccomp), `/tmp` isolado e escolha de sandboxes aninhadas.
- As alterações são aplicadas na hora. O Appseal mantém o script de inicialização em `~/.local/bin` e a entrada no menu de aplicativos.
- As configurações são mantidas quando você move o AppImage para outra pasta.
- Interface em 20 idiomas; por padrão usa-se o idioma do sistema (veja [Idiomas](#idiomas)).
- Janela adaptável: funciona em telas a partir de 360 px, inclusive em celulares. Em telas estreitas, a lista de aplicativos e as configurações aparecem uma de cada vez; em telas largas, lado a lado.

## Idiomas

Russo, português do Brasil, português de Portugal, italiano, inglês, alemão, francês, polonês, árabe, ucraniano, turco, espanhol, japonês, chinês simplificado e chinês tradicional. Coreano, neerlandês e vietnamita também estão disponíveis. Sueco e finlandês também estão disponíveis.

- **Padrão:** o Appseal usa o idioma do sistema (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Se não houver tradução para ele, a interface fica em inglês.
- **Escolha manual:** Todos os AppImages → Configurações compartilhadas → Idioma. Os nomes dos idiomas aparecem em cada próprio idioma. A escolha vale após reiniciar; «Padrão do sistema» volta à seleção automática.
- O árabe é exibido da direita para a esquerda.
- As mensagens apresentadas por `appseal --run` são traduzidas, assim como o resumo de `--sync`; as mensagens de erro individuais de `--sync` ainda não são traduzidas. O relatório `--diagnose` e as próprias mensagens do Appseal nos registos e nos scripts wrapper gerados estão atualmente apenas em inglês.

Para adicionar ou corrigir uma tradução, veja [docs/TRANSLATING.md](docs/TRANSLATING.md) (em russo, com um resumo em inglês).

## Instalação

Processadores compatíveis: `x86_64` e `aarch64` (ARM64). O sistema precisa ter `bubblewrap` e `xdg-dbus-proxy` (este é necessário para os portais).

**Pelo pacote pronto (mais fácil).** Baixe o arquivo para o seu processador na página [Releases](https://github.com/TamikHui/Appseal/releases) e instale:

```bash
flatpak install --user ./appseal-<versão>-x86_64.flatpak    # PCs e notebooks comuns
flatpak install --user ./appseal-<versão>-aarch64.flatpak   # ARM64
```

Use `uname -m` para ver a sua arquitetura. O Flatpak baixa o runtime GNOME do Flathub sozinho. Para verificar o download: `sha256sum -c SHA256SUMS --ignore-missing`.

**Pelo código-fonte:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # compila o Flatpak, instala e inicia (os testes não são executados)
```

Mais sobre a compilação: [docs/BUILDING.md](docs/BUILDING.md) (em russo).

## Como funciona

O Appseal não inicia os aplicativos por conta própria. Para cada AppImage ele grava um script de inicialização (`~/.local/bin/appseal-<nome>-<hash>`) e um arquivo `.desktop`. O script monta os argumentos do `bwrap` a partir das suas permissões e inicia o AppImage. Os perfis ficam em `~/.config/appseal/profiles/`.

## Limitações conhecidas

- **Salvar ao lado do arquivo original.** Com «Portal: seletor de arquivos», o aplicativo recebe apenas o arquivo escolhido e não consegue criar um novo ao lado dele; o resultado fica como um arquivo oculto `.xdp-…`. Para esses aplicativos (por exemplo, o compressO), ative a pasta necessária, como «Vídeos», e desative o portal do seletor de arquivos, ou escolha a pasta de saída nas configurações do próprio aplicativo.
- **Tema escuro no GTK3/WebKitGTK.** Esses aplicativos não leem o esquema de cores do portal; por isso, com «Portal: aparência» ativado, o Appseal passa o esquema escuro por `GTK_THEME` e pelo arquivo `gtk-3.0/settings.ini`.
- O projeto foi testado no Fedora Atomic. Em outras distribuições pode haver diferenças; relatos de erros são bem-vindos.
- **Botão «Mostrar na pasta».** Aplicativos (compressO e outros em Tauri/Electron) pedem ao sistema que destaque um arquivo por meio de `org.freedesktop.FileManager1`. Isso fica bloqueado na sandbox por padrão: ative «Gerenciador de arquivos: mostrar na pasta». A janela do gerenciador de arquivos abre no sistema, então ele só encontra o arquivo pelo caminho real. Se o aplicativo salvou o resultado em sua pasta pessoal privada (`~/.local/share/appseal/appdata/<id>`), será aberto o lugar errado. Nesses casos, escolha uma pasta de saída entre as disponíveis (por exemplo, «Vídeos»).
- **Celulares.** A adaptação foi verificada automaticamente (janela de 360 px, painéis recolhíveis, botão Voltar, todos os idiomas), mas não em um celular de verdade. Toque, teclado na tela e uso no Phosh precisam ser testados em um aparelho.
- **Outras arquiteturas.** O filtro de chamadas de sistema (seccomp) só é compilado para `x86_64` e `aarch64`. Em `riscv64` ou ARM de 32 bits, por exemplo, os aplicativos rodam sem ele: o botão «Filtro de chamadas de sistema» não faz nada e um aviso aparece no log.

## Segurança do próprio Appseal

Para executar o `bwrap` no sistema, a versão Flatpak precisa de `--filesystem=home` e `--talk-name=org.freedesktop.Flatpak`. São permissões amplas, e você confia essas permissões ao próprio Appseal, não apenas aos aplicativos dentro da sandbox.

## Testes

Os testes são para desenvolvedores e não são executados na instalação normal.

```bash
./build.sh test       # somente os testes
./build.sh check      # testes, depois compilação e instalação
```

Os testes de integração executam o `bwrap` e o `xdg-dbus-proxy` reais e são ignorados se eles não existirem. Os testes de localização e da janela precisam do `msgfmt` (pacote `gettext`); a verificação do modelo de traduções também exige as regras `metainfo.its` (pacote `appstream`). No CI, os testes rodam em `x86_64` e `aarch64`.

## Licença

GPL-3.0-or-later, veja [LICENSE](LICENSE). As alterações estão listadas em [CHANGELOG.md](CHANGELOG.md) (em russo).
