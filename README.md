# 💙 venoyShortcuts

Atalhos para iPhone da **Venoy Studio**. [Instagram @venoystudio](https://www.instagram.com/venoystudio/) · [venoystudio.online](https://venoystudio.online/)

| Atalho | O que faz | Instalar |
|---|---|---|
| 🎬 **vTiktok** | Baixa MP4, MP3 e fotos de carrossel. Preserva a qualidade disponível do vídeo ou oferece uma saída compatível com Fotos. | [Baixar](shortcuts/vTiktok.shortcut?raw=true) |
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

A versão instalada precisa ter o verificador. Se você instalou a primeira edição da coleção, baixe cada atalho atualizado uma vez pelo catálogo. Depois de concluir a tarefa, o atalho consulta [versions.json](versions.json) no GitHub. Quando encontrar uma revisão mais nova, oferece **Abrir atualização**. Na página do GitHub, use **Download raw file**, abra o arquivo novo no iPhone e confirme a substituição em Atalhos. A troca exige sua confirmação. A consulta usa a internet e não exige login.

A estrutura dos arquivos foi verificada e os instaladores estão assinados. Consulte o [roteiro de testes no iPhone](docs/testes-no-iphone.md) ou [relate um erro no GitHub](https://github.com/paulovenoy/venoyShortcuts/issues/new?template=erro-no-iphone.yml). O vTiktok depende de TikMate para vídeo e SaveTik para áudio e fotos. Quando você pede um download, o link da publicação é enviado ao serviço correspondente.

O **vWaterEject** é um som experimental para o alto-falante e não faz diagnóstico nem seca o conector. Para um alerta de líquido, siga as [orientações da Apple](https://support.apple.com/pt-br/102643).

## Atualizar os atalhos

O código está em [tools/build.py](tools/build.py). Aumente o número inteiro `revision` e atualize o rótulo `version` em [versions.json](versions.json) para cada atalho que você for publicar. Use Python 3.10 ou mais recente. Para gerar e validar apenas o vResize:

    python tools/build.py vResize
    python tools/sign.py vResize

Os arquivos de trabalho ficam em **build/**. No Mac, use o assinador do sistema:

    python tools/sign.py --method mac vResize

Se você preferir o serviço de assinatura usado nesta coleção, o comando abaixo envia só o arquivo gerado ao [Shortcuty](https://sign.shortcuty.app/):

    python tools/sign.py --method shortcuty vResize

O arquivo assinado substitui **shortcuts/vResize.shortcut**. Após testar no iPhone, publique o código, o instalador assinado e a revisão de **versions.json** no mesmo commit. Os links no catálogo continuam os mesmos. Para gerar ou assinar a coleção inteira, deixe o nome do atalho em branco.

Também dá para editar no app **Atalhos** e exportar o arquivo para compartilhamento com qualquer pessoa. Se usar esse caminho, mantenha o código correspondente atualizado antes de gerar novamente o mesmo atalho.
