# 💙 venoyShortcuts

Atalhos para iPhone da **Venoy Studio**. [Instagram @venoystudio](https://www.instagram.com/venoystudio/) · [venoystudio.online](https://venoystudio.online/)

| Atalho | O que faz | Instalar |
|---|---|---|
| 🎬 **vTiktok 1.4** | Baixa MP4, MP3 e fotos de carrossel. Preserva a qualidade disponível do vídeo ou oferece uma saída compatível com Fotos. | [Baixar](shortcuts/vTiktok.shortcut?raw=true) |
| 📐 **vResize** | Redimensiona fotos em lote pelo lado mais longo, mantendo a proporção. Escolha 800, 1080 ou 1920 px. | [Baixar](shortcuts/vResize.shortcut?raw=true) |
| 🎞️ **vFrame** | Recorta um trecho de vídeo e transforma em GIF. | [Baixar](shortcuts/vFrame.shortcut?raw=true) |
| 📄 **vPDF** | Transforma fotos, prints ou PDFs compartilhados em um único PDF e abre o seletor de pasta. | [Baixar](shortcuts/vPDF.shortcut?raw=true) |
| ⚡ **vGIF** | Anima uma sequência de fotos com três velocidades. | [Baixar](shortcuts/vGIF.shortcut?raw=true) |
| 💧 **vWaterEject** | Toca um tom experimental de seis segundos ou abre as instruções da Apple sobre alerta de líquido. | [Baixar](shortcuts/vWaterEject.shortcut?raw=true) |
| 🎲 **vDice** | Rola D6, D12, D20 ou D100. | [Baixar](shortcuts/vDice.shortcut?raw=true) |
| 🪙 **vCoin** | Sorteia cara ou coroa. | [Baixar](shortcuts/vCoin.shortcut?raw=true) |
| 🔹 **vQR** | Gera QR Code de um texto ou link. | [Baixar](shortcuts/vQR.shortcut?raw=true) |
| 🔎 **vOCR** | Reconhece texto em uma imagem e permite ler, copiar ou compartilhar. | [Baixar](shortcuts/vOCR.shortcut?raw=true) |
| 🖼️ **vCollage** | Combina fotos em grade ou faixa vertical. | [Baixar](shortcuts/vCollage.shortcut?raw=true) |

## Instalar no iPhone

Baixe o arquivo **.shortcut**, abra em **Arquivos** e toque em **Adicionar Atalho**. Se o GitHub mostrar a página do arquivo, use **Download raw file**. Atalhos que recebem imagens, links, vídeo ou PDF também aparecem no menu **Compartilhar** para os tipos de conteúdo compatíveis.

A estrutura dos arquivos foi verificada e os instaladores estão assinados. Os novos fluxos ainda precisam de teste no iPhone. O vTiktok depende de TikMate para vídeo e SaveTik para áudio e fotos. Quando você pede um download, o link da publicação é enviado ao serviço correspondente.

O **vWaterEject** é um som experimental para o alto-falante e não faz diagnóstico nem seca o conector. Para um alerta de líquido, siga as [orientações da Apple](https://support.apple.com/pt-br/102643).

## Atualizar os atalhos

O código está em [tools/build.py](tools/build.py). Use Python 3.10 ou mais recente. Para gerar e validar apenas o vResize:

    python tools/build.py vResize
    python tools/sign.py vResize

Os arquivos de trabalho ficam em **build/**. No Mac, use o assinador do sistema:

    python tools/sign.py --method mac vResize

Se você preferir o serviço de assinatura usado nesta coleção, o comando abaixo envia só o arquivo gerado ao [Shortcuty](https://sign.shortcuty.app/):

    python tools/sign.py --method shortcuty vResize

O arquivo assinado substitui **shortcuts/vResize.shortcut**. Após testar no iPhone, faça commit do código e do arquivo atualizado. Os links no catálogo continuam os mesmos. Para gerar ou assinar a coleção inteira, deixe o nome do atalho em branco.

Também dá para editar no app **Atalhos** e exportar o arquivo para compartilhamento com qualquer pessoa. Se usar esse caminho, mantenha o código correspondente atualizado antes de gerar novamente o mesmo atalho.
