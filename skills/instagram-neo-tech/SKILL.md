---
name: "instagram-neo-tech"
description: Cria posts e carrosséis de Instagram da NEO TECH (@agencianeotech), agência de IA, no estilo cartaz 3D com o mascote Neo, com imagens prontas e legenda. Use quando Davi pedir post, carrossel ou conteúdo de Instagram da NEO TECH.
---

# Instagram da NEO TECH

Davi dá o tema. Você entrega as imagens prontas (PNG, 1080 x 1350) e a legenda, sem pedir aprovação do roteiro. Só pergunte se o tema puder significar coisas muito diferentes. Esta skill é da NEO TECH: para outra empresa, não use esta identidade nem o Neo.

## A empresa

- **Agência de inteligência artificial.** Perfil: **@agencianeotech**. Site: davifreitax.github.io/neo-tech. WhatsApp: (22) 98159-5324.
- **Mensagem central:** economize com mão de obra e corte custos colocando IA no seu negócio.
- **Serviços:** agentes de IA (atendimento, vendas, cobrança), automação com IA, desenvolvimento (sistemas, aplicativos, sites) e monitoramento de rede e ativos.
- **Não oferece mais:** cabeamento, instalação de Wi-Fi, compra ou conserto de computador.

## O estilo: cartaz 3D com o Neo

Cada peça é uma **cena**, não um slide de apresentação. Quem passa o dedo vê primeiro o Neo fazendo alguma coisa, depois um título enorme, e só então lê.

1. **O Neo é a estrela.** O mascote 3D da marca aparece na capa e na maioria das imagens, sempre em cena diferente. A cena mostra o assunto literalmente: papelada para trabalho manual, `corta-custo` para economia, `atende` para atendimento.
2. **Título gigante, atrás dele.** Na capa, de 1 a 3 linhas curtas, com até 7 palavras no total. Uma linha em cor. O Neo entra um pouco na frente da última linha.
3. **Um mundo de cor por peça:** `cobalto`, `noite`, `gelo` ou `menta`. No máximo dois, e só para marcar uma virada. Não repita o mundo da peça anterior.
4. **Moldura de chip.** Cantos da logo e pinos que ligam uma imagem à outra. O script desenha.
5. **Algo atravessa o corte.** Em carrossel, pelo menos um objeto fica metade em uma imagem e metade na seguinte (`atravessa`), para a pessoa querer deslizar.
6. **Profundidade.** De 1 a 3 objetos soltos na capa: nítidos atrás, desfocados na frente.
7. **Pouco texto, uma ideia por imagem.** Se precisa explicar mais, use mais uma imagem ou a legenda.

Este estilo nasceu do estudo de carrosséis de design que fazem sucesso. Usamos a técnica (camadas, personagem na frente do título, objeto atravessando, cor única), com personagem, moldura, fontes e textos nossos. **Nunca copie** layout, frase, máscara, personagem ou arte de outro perfil, nem personagem de filme, jogo ou desenho, mesmo que Davi mande como referência: extraia a ideia e refaça com o Neo.

## Como fazer

1. **Ache o ângulo.** Uma dor que o dono de empresa reconhece, ligada a dinheiro, tempo ou concorrência. Escreva cinco capas e fique com a que dá vontade de deslizar.
2. **Pesquise** se a peça tiver número, preço ou novidade. Abra a página e guarde a fonte. Sem fonte, tire o número ou mostre a conta.
3. **Planeje as cenas** antes do texto: para cada imagem, qual cena do Neo ou objeto conta aquilo sem ler?
4. **Escreva `peca.json`** (formato abaixo) seguindo `references/textos.md`.
5. **Gere:** `python scripts/gerar.py peca.json saida`. Ele recusa texto longo, cena repetida e objeto em cima de texto. Ajuste o roteiro, não o estilo.
6. **Olhe todas**, lado a lado e no tamanho de celular (uns 400 px). Confira português, se a capa se entende em um segundo, se a cena combina com o texto e se os objetos que atravessam ficaram inteiros entre as duas imagens.
7. **Entregue** os PNG numerados e a legenda pronta para copiar. Cite as fontes, se houver.

Carrossel: de 4 a 6 imagens (capa, 2 a 4 de miolo, final). Post único: 1, do tipo `cartaz`.

## Formato do roteiro

```json
{"mundo": "cobalto",
 "legenda": "O cliente das 22h compra de quem responde às 22h.\n\nSua equipe dorme. A mensagem do cliente, não. Um agente de IA responde na hora, monta o pedido e chama uma pessoa quando o caso pede.\n\nComente IA e a gente te mostra. 🤖\n\n#inteligenciaartificial #automacao #iaparaempresas #agencianeotech",
 "atravessa": [
  {"entre": 1, "objeto": "balao-menta", "y": 960, "tamanho": 300, "giro": -10},
  {"entre": 2, "objeto": "celular", "y": 1010, "tamanho": 400, "giro": 14},
  {"entre": 3, "objeto": "moeda", "y": 1010, "tamanho": 230},
  {"entre": 4, "objeto": "foguete", "y": 1000, "tamanho": 420, "giro": 32}],
 "imagens": [
  {"tipo": "capa", "chamada": "às 22 horas, o seu", "titulo": "Atendimento\n*já dormiu*", "neo": "dorme", "soltos": ["balao", {"objeto": "moeda", "x": 60, "y": 600, "t": 110}]},
  {"tipo": "conversa", "frase": "Domingo, 22h14.\n*Chegou cliente.*", "mensagens": [{"texto": "Vocês entregam amanhã no Centro?"}, {"ia": true, "texto": "Entregamos! Pedido até as 10h sai no mesmo dia. Monto o seu?"}, {"texto": "Quero 3 caixas"}, {"ia": true, "texto": "Pronto. Mando o Pix?"}], "neo": "atende"},
  {"tipo": "versus", "chamada": "A mesma mensagem,", "frase": "*dois finais*", "antes": {"titulo": "Sem IA", "itens": ["Vista às 8h", "Cliente já comprou em outro", "Venda perdida"]}, "depois": {"titulo": "Com IA", "itens": ["Respondida na hora", "Pedido montado", "Pix antes de dormir"]}, "neo": "joia"},
  {"tipo": "passos", "frase": "O que o agente *faz sozinho*", "itens": [{"titulo": "Responde", "texto": "Preço, prazo, horário e entrega"}, {"titulo": "Monta o pedido", "texto": "E manda a cobrança"}, {"titulo": "Chama você", "texto": "Só quando o caso pede uma pessoa"}], "alvo": 3, "neo": "lotus"},
  {"tipo": "final", "chamada": "Quer ver no seu negócio?", "palavra": "IA", "neo": "aponta-voce", "soltos": ["balao", "chip"]}]}
```

| Tipo | Campos | Para que serve |
| --- | --- | --- |
| `capa` | chamada, titulo, neo, soltos? | Parar o dedo. A chamada é a primeira metade da frase; o título completa |
| `cartaz` | chamada?, titulo, neo | Post único, ou uma virada no meio do carrossel |
| `ideia` | chamada?, frase, texto?, neo ou objeto | Uma ideia, com até 190 letras de apoio |
| `passos` | frase, itens (2 a 4: titulo, texto?), alvo? | Lista ou sequência. `alvo` acende um item |
| `conversa` | frase, mensagens (texto, ia?) | Agente de IA em ação |
| `versus` | frase, antes e depois (titulo, itens) | Sem e com IA |
| `numero` | chamada?, numero, frase, fonte | Dado com fonte, ou conta com os números usados |
| `leque` | frase, itens (3: objeto, titulo de 1 palavra), texto? | Três exemplos de uma vez |
| `tela` | frase, foto, neo? | Mostrar um sistema |
| `final` | chamada, palavra, neo | "Comente PALAVRA", com perfil e WhatsApp |

- `*assim*` põe a cor do mundo; `**assim**` deixa forte. No título, use `\n` para quebrar e um `*...*` por linha.
- Todos aceitam `neo` (cena) ou `objeto`, `lado` (`esquerda`, `direita`), `tamanho` (0.6 a 1.1), `soltos` e `mundo`.
- `soltos` aceita só o nome, ou `{"objeto", "x", "y", "t" (tamanho), "g" (giro), "b" (desfoque)}`.
- `atravessa`: `entre` 1 fica entre a primeira e a segunda imagem. Escolha um `y` sem texto nos dois lados; costuma ser de 950 a 1080.

## Cenas do Neo (`neo`)

- **Dor:** `papelada` (soterrado de papel), `atrasado` (correndo com relógio), `grafico-cai`, `dorme` (na lua).
- **Dinheiro:** `dinheiro` (chuva de notas), `corta-custo` (tesoura na conta), `cofre`, `grafico-sobe`, `ima` (atrai clientes).
- **IA trabalhando:** `atende` (fone e balões), `celular`, `programa`, `papeis-ok`, `lotus` (faz tudo ao mesmo tempo), `forte`, `equipe` (três Neos), `monitora`, `guarda` (escudo e servidor).
- **Ideia e virada:** `ideia`, `pensa`, `lupa`, `xadrez`, `foguete`, `heroi`, `heroi-voa`, `campeao`, `rei`, `cafe`, `presente`.
- **Falar com a pessoa:** `oi`, `aponta-voce`, `aponta-cima`, `joia`, `megafone`.

**Objetos:** moeda, cedula, documento, balao, balao-menta, engrenagem, raio, estrela, chip, celular, celular-grafico, notebook, notebook-grafico, grafico, grafico-cai, foguete, lampada, alvo, relogio, megafone, lupa, xicara, trofeu, cofre, servidor, camera, ima, escudo, envelope, ampulheta, calendario, coroa, seta, nuvem, pilha.

**Telas** (`foto`): ia-equipe.jpg, ia-atendimento.jpg, ia-documentos.jpg, ia-perguntas.jpg, ia-assistente.jpg, dev-portal.jpg, dev-aplicativo.jpg, dev-codigo.jpg, monitoramento.jpg. São ilustrativas. Davi também pode mandar a dele.

**Falta uma cena?** Crie no Blender, de graça: veja `references/neo3d.md`. Leva alguns minutos e vale a pena quando o tema pede algo próprio (dentista, mercado, Natal). É o que mantém o perfil sempre novo.

## Não fazer

- Capa sem o Neo, com foto de banco de imagem ou só com texto.
- Número, porcentagem de economia, cliente, depoimento ou resultado inventado.
- Dizer que a IA "substitui todo mundo". Diga o que ela assume e o que fica com a equipe.
- Preço ou prazo da NEO TECH que Davi não informou.
- Logo, personagem, rosto ou arte de terceiros. Citar um produto pelo nome é permitido.
- Publicar no Instagram ou enviar para alguém sem Davi pedir.
