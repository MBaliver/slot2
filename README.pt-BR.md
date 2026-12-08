<div align="center">

# Slot2 — mGBA para New 3DS

*Um frontend de mGBA para New 3DS que transforma cada backup de GBA em um título próprio do Menu HOME, com painel na tela de toque*

<p>
  <a href="https://github.com/MBaliver/slot2/releases">
    <img src="https://img.shields.io/github/v/release/MBaliver/slot2?include_prereleases&label=Baixar&style=for-the-badge&color=E57A3C&labelColor=14171C" alt="Baixar Última Release">
  </a>
  <a href="https://mbaliver.github.io/slot2/">
    <img src="https://img.shields.io/badge/Web-Abrir-E57A3C?style=for-the-badge&labelColor=14171C" alt="Abrir a versão web">
  </a>
  <img src="https://img.shields.io/badge/Plataforma-New%203DS%20%2F%202DS%20XL-2A3038?style=for-the-badge&labelColor=14171C" alt="Exclusivo New 3DS">
  <a href="https://github.com/mgba-emu/mgba">
    <img src="https://img.shields.io/badge/Emulador-mGBA-2A3038?style=for-the-badge&labelColor=14171C" alt="Baseado no mGBA">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Licen%C3%A7a-MPL--2.0-2A3038?style=for-the-badge&labelColor=14171C" alt="Licença MPL-2.0">
  </a>
</p>

<p>
  <a href="README.md"><strong>🇺🇸 English</strong></a> &nbsp;·&nbsp; <strong>🇧🇷 Português (Brasil)</strong>
</p>

<br>

<a href="#screenshots">
  <img src="docs/screenshots/hero-showcase.png" alt="Slot2 no New 3DS — menu de pausa, controles de toque e restore points" width="100%">
</a>

<p>
  <sub><em>Capturas de tela dupla do emulador Azahar: menu de pausa, controles de toque durante o jogo e restore points no Night Mode. O jogo é Sunset Sail, uma demo feita para este projeto.</em></sub>
</p>

<p>
  <a href="#screenshots"><strong>Screenshots</strong></a> &nbsp;•&nbsp;
  <a href="#recursos"><strong>Recursos</strong></a> &nbsp;•&nbsp;
  <a href="#como-usar"><strong>Como Usar</strong></a> &nbsp;•&nbsp;
  <a href="#controles-e-opções"><strong>Controles</strong></a> &nbsp;•&nbsp;
  <a href="#compilando-a-partir-do-código-fonte"><strong>Build</strong></a>
</p>

</div>

---

O Slot2 pega um backup de Game Boy Advance e gera um **`.cia`** com ícone, banner e configurações próprias. O título abre direto no jogo, em um [mGBA](https://github.com/mgba-emu/mgba) personalizado, e a tela inferior vira um painel de toque com **fast forward, quatro slots de restore point e opções**.

Há dois jeitos de usar. A [**versão web**](https://mbaliver.github.io/slot2/) não precisa de instalação: identifica a ROM, encontra as artes e gera o `.cia` dentro do navegador. O **app para Linux** faz o mesmo e também instala no 3DS por Wi-Fi com o [3dsDL](https://github.com/ankushKun/3dsDL). **Nenhum jogo é incluído, e suas ROMs nunca são enviadas a um servidor: só vão para o seu 3DS.**

> [!IMPORTANT]
> **Travamento conhecido em console real.** O primeiro título testado em um console real abriu e rodou, mas depois travou tudo, e foi preciso desligar o console à força. A causa ainda é desconhecida. Até ela ser encontrada, conte com travamentos, salve dentro do jogo com frequência e teste primeiro um título só. O banner 3D não foi descartado: o banner **Flat** evita esse risco. Todo o resto foi testado apenas no emulador Azahar.

---

## Screenshots

### No 3DS

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-controls.png" alt="Controles de toque durante o jogo" width="265"><br>
      <strong>Controles de Toque</strong><br>
      <sub>Crie e carregue restore points sem pausar</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-menu.png" alt="Menu de pausa" width="265"><br>
      <strong>Menu</strong><br>
      <sub>Continuar, restore points, reset, slots e opções</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-slots.png" alt="Todos os restore points" width="265"><br>
      <strong>Restore Points</strong><br>
      <sub>Quatro slots com imagem, data e hora</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-load-confirm.png" alt="Load pedindo o segundo toque" width="265"><br>
      <strong>Sem Diálogos</strong><br>
      <sub>Toque de novo em até 5 segundos para confirmar</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-fast-forward.png" alt="Fast forward ligado" width="265"><br>
      <strong>Fast Forward</strong><br>
      <sub>2x, 3x ou 4x, pelo toque ou no ZR</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-hidden.png" alt="Controles escondidos" width="265"><br>
      <strong>Hide</strong><br>
      <sub>Tela inferior escura enquanto você joga</sub>
    </td>
  </tr>
</table>

### Night Mode

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/night-controls.png" alt="Controles de toque no Night Mode" width="265"><br>
      <strong>Controles de Toque</strong><br>
      <sub>Tema escuro em toda a tela inferior</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/night-slots.png" alt="Restore points no Night Mode" width="265"><br>
      <strong>Restore Points</strong><br>
      <sub>Mesmo layout, mais confortável</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/night-options-screen.png" alt="Opções de tela" width="265"><br>
      <strong>Opções</strong><br>
      <sub>Salvas separadamente para cada jogo</sub>
    </td>
  </tr>
</table>

### Injector

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-banner-3d.png" alt="Injector com a prévia do banner 3D" width="400"><br>
      <strong>Banner 3D</strong><br>
      <sub>O jogo na tela de um console em 3D</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-icon.png" alt="Arte e enquadramento do ícone" width="400"><br>
      <strong>Ícone</strong><br>
      <sub>Caixa, tela de título, logo ou imagem sua</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-settings.png" alt="Configurações do jogo" width="400"><br>
      <strong>Configurações</strong><br>
      <sub>Como o jogo começa, nome e tipo do save</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-installed.png" alt="Título instalado no 3DS" width="400"><br>
      <strong>Gerar e Instalar</strong><br>
      <sub>Direto no 3DS ou como arquivo .cia</sub>
    </td>
  </tr>
</table>

<details>
<summary><strong>Mais screenshots — confirmações, opções, banner plano, tema escuro</strong></summary>
<br>

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-zl-confirm.png" alt="Quick Save no ZL pedindo confirmação" width="255"><br>
      <strong>Quick Save no ZL</strong><br>
      <sub>Pergunta antes de substituir um slot</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-reset-confirm.png" alt="Reset pedindo confirmação" width="255"><br>
      <strong>Reset</strong><br>
      <sub>O mesmo segundo toque</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-options-controls.png" alt="Opções de controle" width="255"><br>
      <strong>Opções de Controle</strong><br>
      <sub>ZR, ZL e C-Stick</sub>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-banner-flat.png" alt="Banner plano" width="400"><br>
      <strong>Banner Plano</strong><br>
      <sub>Arte e uma placa com o nome</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-night.png" alt="Injector no tema escuro" width="400"><br>
      <strong>Tema Escuro</strong><br>
      <sub>Segue o sistema</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/web-built.png" alt="Versão web com um título pronto" width="400"><br>
      <strong>Versão Web</strong><br>
      <sub>Gera o .cia no navegador</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/web-night.png" alt="Versão web no tema escuro" width="400"><br>
      <strong>Versão Web, Tema Escuro</strong><br>
      <sub>O mesmo editor, sem instalar nada</sub>
    </td>
  </tr>
</table>

</details>

<sub>As capturas do injector usam um 3dsDL simulado. A fonte da tela inferior é a substituta do Azahar; o console real usa a dele.</sub>

---

## Recursos

| Área | O que faz |
| --- | --- |
| **Identificação** | Encontra título, publisher e ano pelo CRC32 nos dados No-Intro do libretro. Hacks e revisões são reconhecidos pelo código do jogo. |
| **Artes** | Caixas, telas de título, imagens do jogo e logos do libretro-thumbnails, arte de outro jogo ou imagem sua. Ícone com zoom e posição. |
| **Banner do Menu HOME** | Um console 3D (modelo do mGBA) com o jogo na tela, sobre uma placa com nome e ano, ou uma imagem plana. |
| **Tela de toque** | Restore points com imagem, fast forward, menu de pausa, modo escondido com tela escura e Night Mode. Carregar, substituir, resetar e apagar confirmam com um segundo toque. |
| **Configurações por jogo** | Escolhidas no injector, alteráveis no console e guardadas junto dos saves daquele jogo. |
| **Instalação** | Envia, confere e instala pelo 3dsDL via Wi-Fi. Se falhar, o `.cia` pronto continua disponível para baixar. |
| **Versão web** | Roda no GitHub Pages, com makerom e bannertool em WebAssembly. Os mesmos títulos, sem instalação com um clique. |
| **Lote e linha de comando** | Várias ROMs de uma vez no navegador ou, com o app, tudo pelo terminal. |

---

## Requisitos

> [!IMPORTANT]
> **Exclusivo para New Nintendo 3DS / New 3DS XL / New 2DS XL**, com Custom Firmware (**Luma3DS**). Os `.cia` não funcionam em um 3DS, 3DS XL ou 2DS originais.

- **Seus próprios backups de GBA** (`.gba`, ou `.zip` com um dentro).
- **Versão web:** um navegador recente no computador. Testada no Firefox.
- **Windows e macOS:** use a [**versão web**](https://mbaliver.github.io/slot2/). O app existe só para Linux; não há app para Windows nem macOS.
- **App para Linux:** PC **Linux x86_64** com **Python 3.11+**, `ffmpeg` e `rsvg-convert` (pacote `librsvg` ou `librsvg2-bin`), e glibc 2.38 ou mais nova (Ubuntu 24.04, Debian 13, Fedora 39). Outros sistemas não foram testados.
- Opcional, para instalar por Wi-Fi: [**3dsDL**](https://github.com/ankushKun/3dsDL) no 3DS.

---

## Como Usar

### No navegador

1. Abra [**mbaliver.github.io/slot2**](https://mbaliver.github.io/slot2/) e solte as ROMs na página.
2. Confira título, artes e configurações e escolha **Build .CIA**.
3. **Open 3dsDL** leva à página do seu 3DS, onde o arquivo pode ser enviado e instalado. **3DS address** muda o endereço. Ou copie o arquivo para o cartão SD e instale com qualquer gerenciador de títulos.

Um título gerado aqui e outro gerado pelo app têm o mesmo Title ID e os mesmos saves, desde que o *Save file name* seja igual.

### App para Linux, com instalação por Wi-Fi

1. Baixe **`slot2-linux-x86_64.zip`** na página de [**Releases**](https://github.com/MBaliver/slot2/releases) e extraia.
2. Execute. O injector abre no navegador:
   ```bash
   ./slot2/slot2
   ```
3. Solte as ROMs na página. Confira título, artes e configurações.
4. Escolha:
   - **Build & install on 3DS:** abra antes o 3dsDL no console. Clique em **3DS not found** para informar o endereço que ele mostra e escolha **Allow** no 3DS.
   - **Download .CIA:** copie para o cartão SD e instale com qualquer gerenciador de títulos.

<details>
<summary><strong>Linha de comando</strong></summary>

```bash
./slot2 jogo.gba                          # gera o .cia nesta pasta
./slot2 --install --host 3ds.local *.gba  # gera, envia e instala
./slot2 --banner flat --night 1 jogo.gba  # opções do título
./slot2 --help                            # todo o resto
```

</details>

> [!TIP]
> **Gerar um jogo de novo mantém os saves**, desde que o *Save file name* seja o mesmo. Saves, restore points e configurações ficam em `sdmc:/mGBA/forwarders/`. As configurações do novo `.cia` substituem as alteradas no console.

---

## Controles e Opções

| Controle | Ação |
| --- | --- |
| **Direcional / Circle Pad, A, B, L, R, START, SELECT** | Controles do jogo |
| **X** ou **Menu** | Menu de pausa |
| **ZR** | Fast forward: segurar, alternar ou desligado |
| **ZL** | Quick Save no slot atual *(pergunta antes de substituir)* ou desligado |
| **C-Stick esquerda / direita** | Troca de slot, ou desligado |
| **Toque** | Tudo na tela inferior |

- **Screen:** Night Mode, tamanho (Pixel perfect, Fit, Stretch), filtro, ghosting e tela inferior (Controls, Dimmed, Off).
- **Controls:** velocidade do fast forward, ZR, ZL e C-Stick.

---

## Compilando a partir do Código-Fonte

```bash
# Use dkp-pacman (ou pacman, no Arch)
sudo dkp-pacman -S 3ds-dev 3ds-zlib 3ds-libpng
git clone https://github.com/MBaliver/slot2.git && cd slot2
emulator/build.sh          # baixa o mGBA, aplica o patch, compila e preenche injector/runtime
injector/slot2       # roda a partir do repositório
tools/package.sh           # arquivos da release em dist/

tools/build-wasm.sh        # makerom e bannertool em WebAssembly (baixa o Emscripten)
tools/build-site.sh        # a versão web, em _site/
python3 -m http.server -d _site
node --test web/tests/core.test.mjs
```

Compilado com devkitARM r68, libctru 2.7.1 e citro3d 1.7.1. O `makerom` e o `bannertool` são baixados e conferidos por `tools/fetch-3ds-tools.sh`.

### Estrutura do Repositório

- `injector/` — o app: identificação, artes, banners, montagem do `.cia`, cliente do 3dsDL, página e linha de comando.
- `web/` — a versão web: a mesma lógica em JavaScript, e seus testes.
- `emulator/` — as mudanças no mGBA em um patch, e o script de build.
- `tools/` — download das ferramentas de 3DS, empacotamento, build da versão web, ícones, capturas e controle do Azahar.
- `docs/` — [como funciona](docs/how-it-works.md) (em inglês), capturas e a demo Sunset Sail.

---

## Relatando um Problema

Informe a release usada, ou que foi a versão web e qual navegador, o CRC mostrado em *Saves*, o modelo do console e o que aconteceu. **Não anexe ROMs nem arquivos `.cia`.**

---

## Sobre, Créditos e Licença

- **Projeto:** [**MBaliver**](https://github.com/MBaliver).
- **Emulador e modelo 3D do console:** [**mGBA**](https://mgba.io), de Jeffrey Pfau e colaboradores.
- **Dados e artes:** [libretro-database](https://github.com/libretro/libretro-database) e [libretro-thumbnails](https://github.com/libretro-thumbnails), baixados quando necessário e não incluídos aqui. A versão web serve uma cópia reduzida dos dados (CC BY-SA 4.0).
- **Ferramentas:** [makerom](https://github.com/3DSGuy/Project_CTR), [bannertool](https://github.com/Epicpkmn11/bannertool), [3dsDL](https://github.com/ankushKun/3dsDL) (usado só pela interface Wi-Fi). Ícones do [Lucide](https://lucide.dev), fonte da versão web [Inter](https://rsms.me/inter).
- **Aviso:** Projeto de fã sem fins comerciais, não feito, endossado ou apoiado pela Nintendo. *Game Boy Advance* e *Nintendo 3DS* são marcas da Nintendo. Nenhum jogo, save ou arte comercial é incluído. Use backups de jogos que você possui.
- **Licença:** [MPL-2.0](LICENSE). O controle de testes `devcmd` é GPL-3.0, assim como o emulador compilado que o contém. Detalhes em [THIRD_PARTY.md](THIRD_PARTY.md).

### Uso de IA

O Claude Opus 5.5 ajudou a escrever o injector, a versão web, a interface da tela de toque e a documentação, sob a direção e as decisões de design de MBaliver, com verificação no Azahar.
