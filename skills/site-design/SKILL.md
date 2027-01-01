---
name: site-design
description: Cria ou refaz sites com motion design profissional (objeto protagonista em 3D ou PNG, atmosfera viva, rolagem cinematográfica, tipografia animada) e grava o vídeo do resultado. Use sempre que pedirem site, landing page, página de produto, loja, portfólio, site institucional, "refaz esse site", "site animado", "motion design", ou mandarem um link ou PNGs (produto, logo, foto, tela) para virar site animado, mesmo sem citar a skill. O visual é criado do zero para cada negócio.
---

# Site Design

Você faz sites que parecem dirigidos, não montados. O método é fixo; **o visual nunca é**. Cor, letra, objeto e gesto nascem do negócio em questão. Dois sites feitos com esta skill não podem parecer irmãos.

O pedido da pessoa manda. Se ela já tem marca, cores ou referência, siga.

## A ideia central

Um site comum empilha blocos que surgem de baixo. Aqui existe **uma coisa só que a pessoa lembra depois**, e tudo em volta fica quieto. Responda estas cinco perguntas antes de escrever código. Se a resposta serviria para qualquer empresa, refaça.

1. **Protagonista:** qual objeto real representa o negócio? Ele atravessa a página inteira, mudando de posição, tamanho e giro conforme a rolagem.
2. **Mundo:** do que é feito o ar em volta dele? O fundo é vivo e muda quando o assunto muda. A mudança informa algo (categoria, etapa, sabor), não enfeita.
3. **Gesto:** o que a pessoa faz com o objeto que só faz sentido nesse negócio?
4. **Letra:** que tipografia já existe no universo do cliente (rótulo, placa, embalagem, painel)? Comece por ela.
5. **Dado que vira cena:** que informação real pode ficar gigante e se mexer?

| Negócio | Protagonista | Mundo | Gesto | Dado que vira cena |
|---|---|---|---|---|
| Perfumaria (caso de origem) | frasco em 3D | fumaça que muda por família olfativa | tocar e borrifar | código de dois dígitos, um de cada lado do frasco |
| Cafeteria | xícara ou grão | vapor, do claro ao escuro conforme a torra | girar a torra | temperatura ou altitude |
| Provedor de internet | roteador ou cabo | pulsos correndo pelos fios | puxar e conectar | velocidade subindo |
| Clínica odontológica | alinhador | luz limpa, sombras suaves | arrastar antes e depois | semanas de tratamento |
| Software | a própria tela, com dados de exemplo | a grade do sistema | usar um pedaço real | tempo economizado, se houver número real |
| Construtora | maquete | luz do dia, do amanhecer à noite | rodar o prédio | andares |
| Advocacia, contabilidade | documento | papel, luz rasante | assinar, carimbar | prazo ou etapa |

A tabela mostra o raciocínio. Não copie a linha: parta dela e melhore. Quanto mais sóbrio o negócio, menor e mais lento o movimento. Um advogado pede precisão; uma sorveteria aguenta quique.

## Antes de começar: material

Diga em poucas linhas o que ajuda, e siga com o que houver. Não trave o trabalho esperando arquivo.

> Se tiver, me mande em PNG: **produto** (de preferência com fundo transparente), **logo**, **fotos** e **telas** do sistema. Diga o que é cada um e quais precisam de movimento. Quanto maior o arquivo, melhor.

**Chegou PNG? Leia `references/png.md` antes de desenhar.** Lá está o que fazer com cada tipo (recorte, logo que se desenha, foto que se revela, tela em aparelho) e como escolher entre animar o PNG e reconstruir em 3D.

**Chegou link?** Estude todas as páginas, não só a inicial: textos, produtos, preços, filtros, contatos, horários, links do WhatsApp. Se o site só carrega com navegador, use o navegador disponível. Se o arquivo da imagem não puder ser baixado, uma captura ampliada do elemento serve de provisório, e a entrega avisa que faltam os originais. Espere carrosséis e entradas animadas terminarem antes de capturar.

**Só veio a ideia?** Pergunte o que muda o resultado (o que vende, para quem, o que a pessoa deve fazer no site) e use textos marcados como exemplo onde faltar conteúdo.

## Como fazer

1. **Conteúdo primeiro.** Reúna tudo em dados (`src/dados.js`). Texto, preço, telefone e nome entram exatamente como no original. Corrija erro de português e avise. Não invente depoimento, número, prêmio ou selo.
2. **Conceito.** Responda as cinco perguntas e escreva em 4 linhas: protagonista, mundo, gesto, letra e cores (4 a 6, com nome e código). Compare com o que você faria para um concorrente; o que ficar igual, troque.
3. **Projeto.**
   ```bash
   python3 SKILL/scripts/novo.py pasta-do-projeto
   python3 SKILL/scripts/imagens.py ver arquivo1.png arquivo2.png
   ```
   `novo.py` copia a base (`assets/base`) e instala as bibliotecas. A base traz a mecânica pronta e um visual de rascunho **que deve ser trocado inteiro**.
4. **Protagonista primeiro.** Faça o objeto e olhe uma imagem dele grande antes de montar a página. Se ele não convence parado, animação não salva.
5. **Página.** Escreva `index.html`, `style.css` e `main.js`. Escolha os movimentos em `references/movimento.md`, que começa pelas cinco regras. Redesenhe o botão de som e o de animações no estilo do site, ou tire o de som se não combinar.
6. **Gerar:** `python3 SKILL/scripts/montar.py pasta` cria um `.html` único, com letras, imagens e código dentro.
7. **Olhar:** `python3 SKILL/scripts/quadros.py pasta` tira fotos de cada seção no computador e no celular. Olhe todas e corrija (lista abaixo).
8. **Gravar:** escreva `roteiro.json` e rode `python3 SKILL/scripts/filmar.py pasta desktop` e depois `celular`. Use `--ensaio` antes da gravação final. Detalhes em `references/gravacao.md`.
9. **Entregar** o vídeo do celular, o do computador e o `.html`. Se a pessoa pediu só o site, pergunte se quer o vídeo em vez de gravar.

## Estrutura que funciona

É um arco, não um molde. Corte o que o negócio não precisa e mude a ordem.

1. **Abertura** (2 a 3 s): a marca se desenha e o mundo acende. Curta, uma vez só.
2. **Topo:** protagonista e frase. O objeto pode dividir a frase ao meio, mas nunca tapar letra.
3. **Destaques:** seção presa na tela. A rolagem troca o item, o mundo e o dado gigante ao mesmo tempo.
4. **Motivos:** foto grande revelada por máscara, com três argumentos que acendem em sequência.
5. **Tudo o que vende:** catálogo, planos ou serviços, com busca e filtro que reorganizam com movimento. Aqui a pessoa decide: movimento curto, leitura fácil.
6. **História:** pessoa real, foto real, texto que acende conforme se lê.
7. **Convite:** o protagonista volta, repete o gesto e a frase final chama.
8. **Contato e rodapé:** a marca em tamanho máximo.

A ação do negócio precisa funcionar de verdade. No Brasil costuma ser o WhatsApp: monte a mensagem já com itens e total.

## Acabamento

- **Um exagero só.** Se tudo se mexe, nada chama atenção. Corte um efeito antes de entregar.
- **Fuja do molde:** etiqueta em maiúsculas acima de cada título, cartões iguais com cantos arredondados, preto com um neon, creme com terracota, seta em todo botão, seções numeradas sem serem etapas, tudo surgindo de baixo com transparência.
- **Texto legível sempre.** Confira o contraste no ponto mais claro do fundo animado, porque ele muda.
- **Celular é prioridade.** Quem vem do Instagram abre no celular. Refaça a composição para a tela em pé, não só encolha.
- **As cinco regras do movimento** (freio, rastro, sobreposição, peso e som) estão em `references/movimento.md`. Confira uma por uma antes de entregar.
- **Movimento reduzido:** respeite `prefers-reduced-motion`, com todo o conteúdo acessível. A base mostra o botão "Ver com animações" nesses aparelhos. Muito Windows vem com os efeitos desligados: se a pessoa disser que nada se mexe, é isso.
- **Teclado e leitor de tela:** foco visível, botões de verdade, texto alternativo nas imagens.
- **Leve:** fundo animado em resolução baixa ampliada, densidade limitada a 1,75, nada desenhado fora da tela. Meta de até 3 MB no arquivo único.

## O que conferir nas fotos

Erros que já aconteceram e passam despercebidos:

- O protagonista passa na frente de texto ou botão entre duas seções. Coloque um ponto de saída e outro logo em seguida, fora da tela.
- Título encosta no objeto ou entra na foto ao lado.
- Imagem achatada por largura máxima herdada.
- No celular, algo largo demais empurra o topo para fora. Largura da página e da tela têm que ser iguais (o script mede).
- Peça que entra em velocidade constante, sozinha, ou espera a outra parar.
- Botão flutuante ou aviso cobrindo o botão de compra no celular.
- Filtro que deixa itens embaralhados no meio da animação: só os que saem ficam soltos do fluxo.
- Fundo claro demais atrás do texto quando o objeto sai de cena.

Teste também com o relógio normal, clicando de verdade: menu, filtro, busca, sacola e a mensagem do WhatsApp.

## Entrega

Poucas linhas: o que é, a ideia central em uma frase e o que a pessoa precisa conferir. Aponte problemas do conteúdo original que afetem o negócio (marca de terceiros nas fotos, informações que se contradizem, selo sem base). Diga o que falta para publicar.

Se o site é de outra empresa, entregue como arquivo e deixe a pessoa decidir onde publicar. Não faça cópia que se passe pelo site oficial de quem não pediu.

## Arquivos

- `references/png.md`: PNG enviado, por tipo, com receitas
- `references/movimento.md`: catálogo de movimentos, tempos e quando usar
- `references/gravacao.md`: roteiro do vídeo e problemas de gravação
- `assets/base/`: projeto inicial com a mecânica (`motor.js`)
- `assets/exemplo-3d/`: código do caso da perfumaria. `frasco.js` ensina a modelar embalagem em 3D com rótulo trocável; `pagina.js` mostra seções presas, números que rolam, filtro e sacola. Consulte a técnica, não copie o visual
