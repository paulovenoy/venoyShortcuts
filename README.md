<div align="center">

<img src="./assets/venoy-shortcuts-banner.png" alt="Venoy Studio · venoyShortcuts, atalhos para iPhone" width="860" />

# venoyShortcuts

**Doze atalhos para acelerar tarefas no iPhone.**

![iOS • Atalhos](https://img.shields.io/badge/iOS%20%E2%80%A2%20Atalhos-4169E1?style=flat-square) ![Python](https://img.shields.io/badge/Python-111827?style=flat-square) ![12 atalhos](https://img.shields.io/badge/12%20atalhos-4169E1?style=flat-square)

12 atalhos para iPhone. Comece pelo [vFrame](shortcuts/vFrame.shortcut?raw=true) para recortar um vídeo ou pelo [vGIF](shortcuts/vGIF.shortcut?raw=true) para animar fotos.

[Catálogo](#catálogo) · [Instalação](#instalação) · [Atualizações](#atualizações) · [Manutenção](#manutenção)

</div>


---

## Visão geral

Uma coleção de atalhos para mídia, produtividade e pequenas tarefas, com catálogo para instalação e documentação de manutenção.

| Recurso | Experiência |
| :--- | :--- |
| **Mídia** | Redimensionamento, GIFs e colagens. |
| **Utilidades** | PDF, OCR e QR Code. |
| **Diversão** | Dados e cara ou coroa. |

> Use os recursos de mídia apenas com conteúdo ao qual você tenha direito de acesso e reutilização; revise as permissões e os serviços externos antes de instalar.

## Catálogo

No iPhone, toque em **Baixar** na linha do atalho e abra o arquivo no app Atalhos. Confira as ações e os serviços externos antes de permitir o acesso às suas fotos.

### Mídia e criação

| Atalho | O que faz | Instalar |
|:--|:--|:--|
| **vTiktok** | Baixa vídeos MP4, áudio MP3 e fotos de carrosséis públicos. | [Baixar](shortcuts/vTiktok.shortcut?raw=true) |
| **vInsta** | Salva Reels e vídeos que o Instagram disponibiliza em páginas públicas de incorporação. | [Baixar](shortcuts/vInsta.shortcut?raw=true) |
| **vResize** | Redimensiona fotos em lote para 800, 1080 ou 1920 px pelo lado mais longo. | [Baixar](shortcuts/vResize.shortcut?raw=true) |
| **vFrame** | Recorta um trecho de vídeo e transforma em GIF. | [Baixar](shortcuts/vFrame.shortcut?raw=true) |
| **vGIF** | Anima uma sequência de fotos em três velocidades. | [Baixar](shortcuts/vGIF.shortcut?raw=true) |
| **vCollage** | Combina fotos em grade ou faixa vertical. | [Baixar](shortcuts/vCollage.shortcut?raw=true) |

### Utilidades

| Atalho | O que faz | Instalar |
|:--|:--|:--|
| **vPDF** | Junta fotos, prints ou PDFs compartilhados em um único arquivo. | [Baixar](shortcuts/vPDF.shortcut?raw=true) |
| **vOCR** | Reconhece texto em uma imagem e permite ler, copiar ou compartilhar. | [Baixar](shortcuts/vOCR.shortcut?raw=true) |
| **vQR** | Cria um QR Code a partir de texto ou link. | [Baixar](shortcuts/vQR.shortcut?raw=true) |
| **vWaterEject** | Toca um tom experimental de seis segundos ou abre o guia da Apple sobre alertas de líquido. | [Baixar](shortcuts/vWaterEject.shortcut?raw=true) |

### Diversão

| Atalho | O que faz | Instalar |
|:--|:--|:--|
| **vDice** | Rola D6, D12, D20 ou D100 para jogos e RPG. | [Baixar](shortcuts/vDice.shortcut?raw=true) |
| **vCoin** | Sorteia cara ou coroa. | [Baixar](shortcuts/vCoin.shortcut?raw=true) |

## Instalação

1. No iPhone, toque em **Baixar** ao lado do atalho. Se abrir a página do arquivo no GitHub, toque em **Download raw file**.
2. Abra o arquivo **.shortcut** em **Arquivos** e toque em **Adicionar Atalho**.
3. Abra o atalho pelo app **Atalhos** ou pelo menu **Compartilhar** de um app que envie conteúdo compatível.

Os arquivos estão assinados e a estrutura foi verificada. A execução no iPhone é acompanhada pelo [roteiro de testes](docs/testes-no-iphone.md). Se algo falhar, [relate o erro](https://github.com/paulovenoy/venoyShortcuts/issues/new?template=erro-no-iphone.yml).

O **vTiktok** envia o link da publicação ao TikMate para vídeos ou ao SaveTik para áudio e fotos. O **vWaterEject** só reproduz um som experimental no alto-falante. Em caso de alerta de líquido, siga as [orientações da Apple](https://support.apple.com/pt-br/102643).

Para usar o **vInsta**, compartilhe um Reel ou cole o link ao executar o atalho. Escolha **Fotos** ou **Arquivos** para salvar o MP4. O atalho consulta o próprio Instagram e depende de a publicação estar pública e permitir incorporação.

## Atualizações

Ao concluir a tarefa, o atalho consulta a [lista pública de atualizações](updates.txt) no GitHub sem pedir login. Se houver uma versão mais nova, toque em **Abrir atualização**, baixe o arquivo e confirme a substituição no iPhone. Se a edição anterior mostrar um erro de dicionário no fim da execução, baixe a versão atual uma vez pelo catálogo acima.

## Manutenção

O [gerador em Python](tools/build.py) usa Python 3.10 ou superior. Para publicar uma revisão, atualize **version** e aumente **revision** no [catálogo de versões](versions.json). Gere e valide o atalho pelo nome:

    python tools/build.py vResize
    python tools/sign.py vResize

Assine com o comando apropriado para o seu ambiente:

    python tools/sign.py --method mac vResize
    python tools/sign.py --method shortcuty vResize

O primeiro usa o assinador do macOS. O segundo envia somente o arquivo gerado ao [Shortcuty](https://sign.shortcuty.app/). Após testar, publique no mesmo commit o código, **versions.json**, **updates.txt** (gerado ao compilar) e o arquivo assinado em **shortcuts/**. Para gerar ou assinar a coleção inteira, omita o nome do atalho.

---

<div align="center">

**VENOY STUDIO · PAULO VENOY**

[Perfil](https://github.com/paulovenoy) · [Venoy Studio](https://venoystudio.online/) · [Instagram](https://instagram.com/paulovenoy)

</div>
