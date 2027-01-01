# Catálogo de movimentos

Escolha de 4 a 6 por site. Cada um precisa explicar algo: mudou o item, esta é a ordem, isto respondeu ao toque.

## Mecânica central: objeto por quadros-chave de rolagem

Não anime o protagonista com um efeito por seção: as emendas brigam. Faça uma lista única de estados presos à rolagem e calcule o estado pela posição atual. Funciona para frente, para trás e com salto de link.

```js
quadros=[{s:0,x:0,y:0,h:.8,ry:0,rz:.05},{s:inicioDestaques,x:0,y:0,h:.84,ry:2*Math.PI,rz:0}, ...]
```

`x` é fração da largura, `y` da altura, `h` a altura do objeto em relação à tela. Refaça a lista quando a tela mudar de tamanho, com valores próprios para celular. Para sumir e voltar por outro lado, use dois quadros seguidos com 2 px de distância.

Camadas: fundo (0), texto que fica **atrás** do objeto (1), objeto (2), texto e botões (3). As seções não podem criar contexto de empilhamento, senão o truque quebra.

## As cinco regras do movimento

Valem para todo site. O `motor.js` já traz cada uma pronta.

| Regra | O que muda | Na base |
|---|---|---|
| Freio | Entra rápido e pousa devagar. Nunca velocidade constante | curvas `entra` (chegada) e `passa` (troca de cena) no GSAP |
| Rastro | O que corre fica borrado só enquanto corre | `sequencia()` borra os primeiros 35% do tempo, apenas em peça pequena e no computador |
| Sobreposição | A próxima peça sai antes de a anterior parar | `sequencia(els, {passo: .07})`: título, apoio e botão começam quase juntos |
| Peso | Estica na direção em que corre, amassa ao parar, mantendo a área | automático no protagonista; `quica(el)` para queda; `aperta(botao)` para o toque |
| Som | Cada movimento importante tem o seu | `toca('pop')`, só depois que a pessoa liga em `botaoSom()` |

- **Troca de cena por objeto:** a cor da próxima seção nasce de um ponto do protagonista e toma a tela. `passagem(secao, {cor, x, y})`. Uma ou duas por site, onde o assunto vira. O texto da seção precisa contrastar com essa cor.
- **A tela não morre:** em cada seção parada, uma coisa continua viva (o mundo, a respiração do objeto). Uma só.
- **Peso combina com o negócio:** sorveteria aguenta `quica`; em advogado ou clínica, passe `max` de .04 no `esticador` e não use queda.
- **Leve:** anime só `transform` e `opacity`. Nada de desfoque em seção inteira, foto grande ou preso à rolagem; nada de `clip-path` ou variável CSS mudando a cada quadro. Foi o que já deixou site travado.
- **Som no site:** começa desligado, com botão visível, e nunca é a única resposta de uma ação. Tipos: `circulo`, `empurra`, `desliza`, `cai`, `pop`, `toque`, `marca`, `brilho`. Rolagem comum não faz som.

## Movimentos

| Movimento | Quando | Como |
|---|---|---|
| Marca que se desenha | Abertura | contorno do SVG de 0 a 100% em 1,5 s, preenche, some |
| Frase partida pelo objeto | Topo | duas metades abrem para os lados ao rolar |
| Letras por trás de uma linha | Títulos | cada letra sobe de dentro de uma máscara, 0,02 s de diferença |
| Troca no verso | Vários itens | o objeto gira, o rótulo troca quando está de costas |
| Dígitos que rolam | Código, preço, ano, velocidade | coluna de 0 a 9 dentro de uma janela |
| Mundo que muda | Categoria, etapa | cores do fundo e da interface juntas em 1,6 s |
| Rajada | Gesto principal | partículas saindo de um ponto real do objeto |
| Máscara que abre | Foto | círculo nascendo do ponto de interesse |
| Virada de foto | Duas fotos em sequência | a segunda sobe cobrindo, a primeira anda mais devagar |
| Argumento em foco | Lista curta | o ativo em 100%, os outros em 30%, tudo visível |
| Reorganizar | Filtro, busca | Flip do GSAP; `absoluteOnLeave`, não `absolute` |
| Queda na prateleira | Catálogo | entra de cima com um quique, em cascata por linha |
| Leitura acesa | História | cada palavra vai de 22% a 100% conforme rola |
| Objeto que reage | Hover, foco | levanta e inclina 3 graus, a cor da categoria acende atrás |
| Traçado de rota | Processo, entrega | linha desenhada pela rolagem |
| Antes e depois | Reforma, estética, limpeza | divisor arrastável |
| Círculo que vira fundo | Mudança de assunto | `passagem()`, nasce de um ponto do objeto |
| Fila com sobreposição | Título, apoio, botão, cartões | `aoVer(secao, () => sequencia(filhos))` |
| Queda com peso | Produto, selo, preço | `quica()`, no máximo uma por tela |
| Tela viva | Software | interface real em HTML com dados de exemplo |

## Tempos

- Resposta ao toque: 0,1 a 0,35 s
- Entrada de texto: 0,9 a 1,3 s, saindo rápido e pousando devagar (`cubic-bezier(.2,.8,.2,1)`)
- Troca de cena: 1,3 a 1,8 s
- Saída: metade do tempo da entrada
- Rolagem suave: Lenis com 0,095
- Seção presa: 1 a 1,4 tela por item. Mais que isso cansa.

## Personalidade

| Clima | Curva | Evite |
|---|---|---|
| Luxo | longa, sem passar do ponto | quique, velocidade |
| Técnico | curta, exata | balanço, desfoque |
| Divertido | mola | lentidão |
| Acolhedor | média, suave | cortes secos |
| Sóbrio | quase parado, só opacidade e máscara | partículas, giros |

## Mundo sem ser fumaça

O fundo da base é uma névoa em shader. Troque o desenho conforme o negócio: ondas de água, pulsos em linhas, grãos caindo, luz de janela andando, grade técnica, papel, céu mudando de hora. Mantenha a mecânica: duas ou três cores que mudam juntas, um foco de luz atrás do objeto e desenho em baixa resolução.
