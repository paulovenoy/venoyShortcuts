# Testar a coleção no iPhone

Instale os arquivos assinados do [catálogo](../README.md) e anote a versão do iOS. Ao testar um atalho a partir de outro app, use **Compartilhar** com o arquivo ou link já selecionado.

| Atalho | Teste | Resultado esperado |
|---|---|---|
| vTiktok | Baixe um vídeo público, um MP3 e um carrossel. | Vídeo reproduz em Fotos, áudio abre em Arquivos e cada foto aparece em Fotos. |
| vInsta | Compartilhe um Reel público que permita incorporação. Teste salvar em Fotos e em Arquivos. | O MP4 reproduz com imagem e áudio, quando presentes na publicação. |
| vResize | Compartilhe duas fotos e escolha 800 px. | As duas cópias aparecem em Fotos com o lado maior de 800 px e a proporção preservada. |
| vFrame | Selecione um vídeo e recorte um trecho curto. | O GIF reproduz o trecho escolhido. |
| vGIF | Selecione três imagens diferentes. | O GIF alterna entre as três imagens. |
| vPDF | Selecione dois prints. | O PDF em Arquivos abre com duas páginas. |
| vCollage | Compartilhe três fotos. Teste grade e faixa vertical. | Cada opção produz uma imagem com as três fotos. |
| vQR | Gere um QR Code de um texto curto e escaneie com outro dispositivo. | O leitor recupera o texto informado. |
| vOCR | Escolha um print com texto claro e toque em Copiar texto. | Ao colar, aparece o texto reconhecido. |
| vDice / vCoin | Execute cada atalho algumas vezes. | O dado retorna um número dentro do intervalo escolhido e a moeda retorna cara ou coroa. |
| vWaterEject | Num iPhone seco, escolha tocar os pulsos. | O áudio toca cerca de seis segundos sem alterar o ajuste de volume. |

Para testar o aviso de atualização, mantenha no iPhone uma versão com verificador anterior à que o GitHub anuncia. Execute uma tarefa até o fim e confira se o aviso abre a página do instalador correto. Repita com a versão atual e confirme que o aviso não reaparece.

Ao relatar um erro, inclua o nome e a versão do atalho, sua versão do iOS, o caminho usado para abri-lo e a mensagem exibida. Se o Atalhos mostrar uma ação destacada, inclua o nome dela.
