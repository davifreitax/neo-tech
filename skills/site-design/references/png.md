# PNG enviado: o que fazer com cada um

## 1. Entender antes de animar

Rode `imagens.py ver` e **olhe cada imagem**. O comando diz tamanho, se há transparência e se o fundo é liso. Depois defina o papel de cada arquivo. Nome de arquivo ajuda (`produto-`, `logo`, `foto-`, `tela-`, `fundo-`), mas confie no que você vê.

Se a pessoa disse quais precisam de movimento, só esses ganham cena própria. Os outros entram parados ou com entrada discreta. Se não disse, escolha **um** protagonista e conte qual foi. Pergunte só quando dois arquivos disputam o papel e errar custaria refazer o site.

PNG enviado é o material da pessoa: não mude rosto, corpo, rótulo, cor do produto ou logo. Recortar, iluminar e mover pode; redesenhar não.

## 2. Por tipo

| Chegou | Trate assim | Movimento |
|---|---|---|
| Produto com fundo transparente | `imagens.py recorta` (só apara a sobra) | Protagonista: percorre a página, inclina com o mouse, brilho passa por cima, sombra acompanha |
| Produto com fundo liso | `imagens.py recorta` tira o fundo; confira as bordas em fundo escuro e claro | Igual acima |
| Produto com fundo cheio | Tente recortar; se a borda ficar ruim, use como foto | Máscara que abre, aproximação lenta |
| Vários produtos | Recorte todos e iguale a altura visual, não a do arquivo | Troca no meio do giro; prateleira com entrada em cascata |
| Mesmo produto em vários ângulos | Ordene os ângulos | Sequência de quadros controlada pela rolagem: gira de verdade |
| Logo | `imagens.py logo` transforma em traço | Desenha o contorno na abertura, depois preenche; rodapé gigante |
| Foto de pessoa ou lugar | Corte pelo rosto ou assunto | Revelada por máscara, aproximação lenta, fundo mais lento que a moldura |
| Tela de sistema | Coloque em aparelho desenhado em CSS | Aparelho inclina, a tela rola por dentro, um detalhe salta para fora ampliado |
| Ilustração ou ícone | Separe em camadas se der | Camadas em velocidades diferentes |
| Arte pronta com texto (post, panfleto) | Extraia as informações e **refaça o texto em HTML** | A arte é referência; texto dentro de imagem não é lido por celular, busca ou leitor de tela |
| Textura ou fundo | Reduza e repita | Deriva lenta |

## 3. PNG animado ou 3D?

**Fique no PNG** quando a imagem é boa, a forma é complexa (comida, roupa, pessoa) ou só há um ângulo.

**Reconstrua em 3D** quando a forma é simples de girar (frasco, lata, caixa, pote, copo, cartão), o rótulo dá para ler e o giro conta algo. Meça as proporções no PNG, monte o perfil e use o rótulo como textura. Veja `assets/exemplo-3d/frasco.js`. Compare lado a lado com a foto; se não parecer o produto da pessoa, volte ao PNG.

Peça tamanho: imagem que ocupa a altura da tela precisa de pelo menos 1400 px de altura. Menor que isso, reduza a presença na tela em vez de esticar.

## 4. Dar volume a um PNG

A base já faz isso em `objetoPNG` (`motor.js`):

- **Inclinação** de até 8 graus seguindo o mouse, com atraso.
- **Brilho:** faixa de luz mascarada pela transparência do próprio PNG.
- **Sombra:** mancha borrada separada, que encolhe quando o objeto sobe.
- **Troca no giro:** a largura fecha até quase zero, a imagem troca e abre de novo. Rápido (menos de 0,5 s), senão parece um cartão.
- **Partículas do mundo** passando na frente e atrás do objeto. É o que mais convence.

## 5. Conferir

- Borda sem halo branco sobre o fundo escuro.
- Partes claras do produto não sumiram no recorte.
- Produtos lado a lado com a mesma escala aparente.
- Peso: WebP com qualidade 85, no tamanho em que aparece vezes 2, no máximo.
