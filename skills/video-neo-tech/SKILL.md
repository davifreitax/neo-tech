---
name: video-neo-tech
description: Cria Reels da NEO TECH - escreve o roteiro, recebe a voz gravada por Davi (ou vídeo) e monta tudo com cortes, legendas, cenas e fundos inéditos. Use quando ele pedir vídeo, roteiro, edição ou mandar gravação.
---

# Vídeos da NEO TECH

Davi dá o tema, você escreve o roteiro, ele grava com a própria voz e manda o áudio. Você devolve o vídeo vertical pronto (1080 x 1920): cortado, legendado, com cenas animadas e a identidade da marca. Não gere voz artificial. **O pedido dele manda.** Não troque o sentido do que ele falou.

- **Só o tema:** entregue o roteiro (abaixo) e pare. O vídeo começa quando a gravação chegar.
- **Áudio** (m4a, mp3, wav): o vídeo inteiro é de cenas. Se ele mandar um roteiro próprio, use para corrigir a legenda.
- **Vídeo gravado:** o mesmo, com ele aparecendo no gancho. Se pedir só corte e legenda, deixe `inserir` vazio e `gancho` e `fechamento` sem título.

## Roteiro

De 90 a 160 palavras (35 a 65 segundos), na fala do dia a dia, em frases curtas. Primeira frase de impacto, já no assunto. Uma ideia por frase, citando coisas que dá para mostrar (aparelho, número de passos, tela). Resumo no fim e um convite só. Nada de "oi, pessoal", dado inventado ou promessa. Entregue o texto corrido, pronto para ler em voz alta, com uma linha em branco onde ele respira. Lembre em uma frase: lugar silencioso, um palmo do microfone e, se errar, repetir a frase inteira.

## O padrão de edição

Regras de Davi. Valem para todo vídeo, sem ele precisar repetir.

- **Falou, apareceu.** A imagem mostra literalmente a palavra dita, na hora em que é dita. Falou planilha: notebook com uma planilha aberta. Falou nota fiscal: a nota na tela. Falou supermercado: dentro do supermercado. Falou cliente preocupado: o cliente preocupado, no lugar dele. `fala.txt` termina com a lista "Falou, mostra": siga essa lista e corrija só o que não couber no sentido da frase.
- **Pessoa grande e dentro do lugar.** Ela preenche a tela, com o ambiente em volta. Nunca pessoa solta sobre fundo liso, nunca miniatura.
- **Dinâmico.** Alterne o tempo todo: lugar, pessoa, tela de aparelho, objeto, robô quando a fala for de IA. Uma cena nova a cada 2 a 4 segundos; em 45 a 60 segundos, de 14 a 22 cenas. Frase com duas coisas vira duas cenas.
- **Pelo menos 60% do vídeo em `acao` e `vitrine`** (o script exige). Cartões (`colunas`, `painel`, `lista`, `fluxo`, `tabela`, `frase`) são pausa para organizar uma ideia: no máximo 3 por vídeo, sempre sobre um ambiente.
- **A legenda nunca para,** qualquer que seja a cena. Em `acao` o título é opcional: use em uma de cada três.
- **Use o acervo inteiro e decida sozinho.** Não peça imagem nem aprovação de cena.

- **Começo sem enrolação:** nada de "oi, pessoal". A primeira frase já traz o assunto, com o título na tela.
- **Ritmo:** algo novo na tela a cada 1 ou 2 segundos; cena de `acao` de 1,5 a 4 segundos, cartão até 6. Sem pausa entre as frases. Total de 35 a 75 segundos.
- **Uma ideia por cena:** título de até 5 palavras com um trecho entre `*asteriscos*` em destaque, uma linha de apoio e um visual.
- **Progresso visível:** vídeo com partes ou lista usa `trilha`, e cada cena marca o seu `passo`.
- **Tela nunca vazia:** o primeiro item entra até 1 segundo depois do começo da cena. Se a fala demora a citar os itens, faça uma cena `destaque` antes.
- **Fechamento:** uma cena de resumo (`lista` ou `tabela`) e a chamada com um pedido só.
- **Tom:** `escuro` é o padrão. `claro` serve para lista rápida ou para o vídeo inteiro; não fique alternando a cada cena.

## Movimento e som

O script aplica as cinco regras em toda cena. Conheça-as para escolher bem e conferir.

1. **Freio:** tudo entra rápido e pousa devagar. Nada anda em velocidade constante.
2. **Rastro:** o que corre fica borrado na direção em que corre, só enquanto corre.
3. **Sobreposição:** o próximo sai antes de o anterior parar. O título entra letra por letra enquanto o objeto já cai.
4. **Peso:** objeto estica na queda, amassa ao bater e assenta. Botão afunda no clique.
5. **Som:** cada coisa que se mexe tem o seu, no quadro exato, mais baixo quando Davi está falando.

**Passagens (`transicao`, opcional em cada cena).** Sem esse campo, o script alterna e não repete as duas últimas. Escolha à mão só quando a fala pedir:

- `empurra`: corrida para o lado. Sequência, "e depois".
- `sobe`: a próxima vem de baixo. Crescimento, próximo passo.
- `circulo`: faixa azul da marca abre em círculo. Virada, revelação, solução.
- `cortina`: onda azul sobe e cobre. Mudança de assunto.
- `mergulho`: a câmera entra na cena. "Veja por dentro", detalhe.
- `encolhe`: a cena vira um cartão e some. Encerrar um problema.
- `corte`: seco, com um tranco leve. Fala rápida, contraste.

**Sons.** Entram sozinhos, lendo o que aparece: passagem, item de lista, balão, tela (`planilha` digita, `whatsapp` avisa, `erro` alerta), gesto e clique. São gerados na hora, sem arquivo de terceiros.

- `"sons": [{"em": 51, "som": "cai"}]` acrescenta um som em uma palavra forte. No máximo três por vídeo. Nomes: `cai`, `pop`, `toque`, `marca`, `clique`, `desliza`, `teclado`, `aviso`, `erro`, `brilho`, `moeda`.
- `"volume_efeitos": 0.7` abaixa todos; `"efeitos": false` tira. Se um som disputar com a voz, a voz ganha.

## Como fazer

1. **Preparar:** `python scripts/preparar.py gravacao pasta`, com uma pasta por vídeo e o nome do tema. Transcreve em português com o tempo de cada palavra e procura o rosto. Na primeira vez baixa o reconhecedor (cerca de 480 MB, do GitHub). Arquivo que está no computador dele: traga pela pasta conectada (até 400 MB). Traga junto o histórico (veja "Nada repetido").
2. **Ler e olhar:** leia `fala.txt` inteiro (cada palavra tem um número) e a lista "Falou, mostra"; se for vídeo, olhe `quadros.jpg`.
3. **Decidir a edição** em `edicao.json`, pelos números das palavras (abaixo).
4. **Editar:** `python scripts/editar.py pasta --historico historico.json --previa` para testar rápido, depois sem `--previa`. Leva de 8 a 15 vezes a duração do vídeo: rode em segundo plano e acompanhe.
5. **Conferir:** `python scripts/conferir.py pasta`. Ele ouve o vídeo pronto e aponta palavra comida por corte. Diferença em nome próprio é normal; palavra faltando, não: ajuste e refaça. Se `editar.py` disser "Falta mostrar", corrija a cena, a menos que a palavra tenha outro sentido ali. Olhe `conferir.jpg` e alguns quadros grandes: rosto livre, legenda sem erro de português, imagem na hora certa. Olhe também uma passagem quadro a quadro (`ffmpeg -ss 2.2 -i video.mp4 -vf "scale=200:-1,tile=9x1" -frames:v 1 passa.png`).
6. **Entregar** `video.mp4` e a legenda do post, e guardar o histórico. Diga a duração antes e depois, o que cortou e qualquer palavra que ficou em dúvida. `capa.jpg` e `legendas.srt` só se ele quiser.

## edicao.json

```json
{
  "cortar": [[8, 12]],
  "corrigir": {"25": "roteador,", "59": "a NEO", "60": "TECH", "61": ""},
  "pausa_maxima": 0.35,
  "destacar": [1, 22],
  "trilha": ["O sintoma", "A causa", "O teste"],
  "gancho": {"titulo": "Seu Wi-Fi cai *toda hora?*", "segundos": 3},
  "inserir": [
    {"de": 0, "ate": 3, "tipo": "cena", "modelo": "acao", "tela": "erro", "fundo": "escritorio", "titulo": "Seu Wi-Fi *cai?*"},
    {"de": 4, "ate": 7, "tipo": "cena", "modelo": "acao", "quem": "mulher:estressado", "fundo": "atendimento"},
    {"de": 13, "ate": 22, "tipo": "cena", "modelo": "acao", "quem": "homem:ligacao", "fundo": "suporte"},
    {"de": 23, "ate": 32, "tipo": "cena", "modelo": "acao", "quem": "roteador", "fundo": "salaestar"},
    {"de": 33, "ate": 41, "tipo": "cena", "modelo": "acao", "quem": "mulher", "tela": "grafico", "fundo": "salatecnica"},
    {"de": 42, "ate": 45, "tipo": "cena", "modelo": "lista", "titulo": "Faça *um teste*", "fundo": "homeoffice",
     "itens": [{"titulo": "Ligue no cabo", "objeto": "plugs-connected", "em": 42}, {"titulo": "Meça a velocidade", "objeto": "gauge", "em": 43}]}
  ],
  "fechamento": {"titulo": "Quer parar de *cair?*", "bloco": "Chame a NEO.", "acao": "Chame no WhatsApp"},
  "musica": null,
  "legenda": "Texto do post"
}
```

- **cortar:** faixas de palavras. Tire frase repetida (fique com a melhor tomada, em geral a última), gaguejo, começo falso e "né", "tipo" que não fazem falta. As pausas saem sozinhas. Na dúvida se algo era erro, mantenha e avise.
- **corrigir:** troca só o texto da legenda. Revise tudo: marca, sigla, número e pontuação. "NEO TECH" costuma sair errado. `""` esconde uma sobra.
- **destacar:** palavras-chave em menta, uma a cada duas ou três frases.
- **gancho:** cartão do começo enquanto Davi aparece, até 8 palavras, com o tema em forma de dor ou pergunta. Se a primeira cena já começa na palavra 0, ele não entra.
- **inserir:** o que entra na tela entre as palavras `de` e `ate`. Cenas em palavras seguidas emendam sozinhas. Só com áudio, use apenas `cena`, da palavra 0 até a última. Varie os modelos: não use o mesmo duas vezes seguidas nem comece todo vídeo do mesmo jeito.
  - `cena`: tela cheia animada. Aceita `titulo`, `texto`, `numero`, `passo`, `tom`, `fundo`, `transicao` e um `modelo`:
    - `acao`: o modelo principal. Filma dentro do ambiente de `fundo` o que estiver em:
      - `quem`: `"mulher:preocupado"`, `"dupla:acordo"`, `"robo"`, `"armadura"` ou um objeto (`"carro"`, `"impressora"`). `plano`: `close`, `medio` (padrão) ou `inteiro`.
      - `tela`: `"planilha"`, `"nota"`, `"whatsapp"`... em close, com o conteúdo se mexendo. `aparelho`: `notebook` (padrão), `monitor`, `celular` ou `tv`.
      - `quem` só com `"homem"` ou `"mulher"` mais `tela`: a pessoa de costas usando o computador, com a tela à vista.
    - `destaque`: um aparelho ou símbolo (`objeto`), ou uma `foto`, em tamanho grande. Pessoa não entra aqui.
    - `colunas`: 2 a 4 opções lado a lado; acende a que está sendo citada.
    - `painel`: cartão de sistema com 1 a 5 linhas que vão se marcando (`cabecalho`, `selo`, `objeto` no canto).
    - `lista`: 2 a 5 linhas que entram uma a uma. Boa para o resumo.
    - `tabela`: compara 2 ou 3 itens; `linhas` com os critérios e `valores` em cada item.
    - `frase`: 1 a 4 linhas enormes que entram com a fala, cada uma com um `objeto` girando em cima (pelo menos uma linha precisa ter). Nada de cena só com texto.
    - `fluxo`: 2 a 4 passos ligados por uma linha. Boa para processo e automação.
    - `conversa`: 2 a 5 balões de mensagem; `quem` é "neo" ou o nome de quem fala.
    - `vitrine`: só o título e o cenário em destaque, filmado. Uma ou duas por vídeo, nos momentos fortes.
    - `assistente`: esfera de pontos que ondula como voz, o assistente virtual próprio da NEO TECH. Boa para falar de IA que ouve e responde.
    - `chamada`: a mesma do fechamento, para quando ele fala o convite. Nesse caso, deixe `fechamento` sem título.
    - Cada item leva `titulo`, `texto`, `objeto` e `em`, o número da palavra em que ele entra.
  - `meia` divide a tela (imagem em cima, ele embaixo); `cartao` flutua sem tapar o rosto; `tela` mostra `foto`, ou `numero` com `fonte`.
- **fechamento:** a chamada animada, 3 segundos: `titulo`, `bloco` (até 3 palavras na faixa azul) e `acao` (o botão; "Seguir @perfil" também vale, com o perfil que Davi informar).
- **musica:** só arquivo que Davi mandar ou com licença livre; ela abaixa sozinha quando ele fala. `"zoom": 1` tira a aproximação entre cortes.

## Acervo

Tudo é criado na hora, em 3D, com ângulo, cor, aparência e composição sorteados para cada vídeo. Comece por `python scripts/acervo.py lista historico.json`: mostra tudo separado por assunto e marca com `*` os ambientes dos últimos 12 vídeos. Prefira os sem marca. Davi manda só o áudio: não peça imagem.

- **Pessoas (`quem`, só em `acao`):** `homem:` ou `mulher:` mais a ação, sempre animada, com rosto, cabelo, pele, roupa e altura sorteados. São 57 ações para cada um:
  - alegria: `feliz`, `acenando`, `comemorando` (confete), `pulando`, `joinha`, `confiante`, `aliviado`, `dancando`, `aplaudindo`, `coracao`, `dinheiro` (chuva de notas), `forte`, `meditando`
  - explicação e ideia: `apresentando`, `explicando`, `ideia` (lâmpada), `pensando`, `duvida` (interrogação), `surpreso`, `apontando`, `procurando` (lupa), `aprovado` (certo), `proibido` (X), `negando`, `silencio`
  - problema: `preocupado` (mão na cabeça), `fritando` (sai fumaça da cabeça), `estressado` (raios), `raiva` (vapor nas orelhas), `triste` (lágrima), `decepcionado`, `assustado`, `cansado` (dormindo na mesa)
  - trabalho e movimento: `digitando`, `atendendo` (fone), `ligacao`, `celular`, `tablet`, `carregando`, `correndo`, `andando`, `atrasado`, `consertando` (placa e chave), `prancheta`, `estudando`, `lendo`, `dirigindo`
  - profissões: `obra` (capacete e colete), `medico` (jaleco), `cozinhando` (chapéu)
  - dia a dia: `cafe`, `selfie`, `jogando`, `vr` (óculos virtuais), `compras`, `empurrando` (carrinho), `viajando` (mochila)
  - em dupla: `dupla:acordo`, `dupla:conversa`, `dupla:tocaaqui`, `dupla:discussao`, `dupla:entrega`, `dupla:ensinando`, `dupla:selfie`
  - `homem` e `mulher` mantêm a mesma aparência no vídeo inteiro, o que permite contar uma história (ela `preocupado`, depois `ideia`, depois `comemorando`). Para outra pessoa, use `homem2`, `mulher2`.
- **Telas (`tela`, só em `acao`):** `planilha`, `estoque`, `grafico`, `painel`, `relatorio`, `whatsapp`, `ia`, `email`, `nota`, `documento`, `arquivos`, `codigo`, `site`, `loja`, `agenda`, `reuniao`, `cameras`, `erro`, `seguranca`, `backup`, `pagamento`, `mapa`, `login`, `busca`, `projeto3d`, `casa` (automação), `velocidade` (internet), `rede` (mapa), `hardware`, `instalando`, `imposto`, `folha` (ponto), `prontuario`, `caixa` (venda), `anuncio` (post), `tarefas`, `formulario`. Os textos são de exemplo; não são dados reais da empresa.
- **Ambientes (`fundo`):** 367 lugares completos feitos com o motor do NEO Planner, em 12 grupos: empresa, tecnologia e informática, redes e nuvem, casa inteligente, cidade e transporte, comércio, serviços, saúde, indústria e campo, ensino e dois grupos de "mundos". Nos mundos, a pessoa anda ao lado de coisas gigantes: componentes (`mundoplacamae`, `mundoprocessador`, `mundoplacadevideo`, `mundomemoria`) e ideias (`mundonuvem`, `mundoseguranca`, `mundoia`, `mundocrescimento`, `mundopapelada`). Use um ou dois mundos por vídeo, na fala abstrata ou no momento forte; quando a fala citar um lugar real, mostre o lugar real. Para a pessoa tomar a tela num mundo, use `acao` com `quem`; `vitrine` mostra o mundo inteiro. Escolha o que combina com a fala (`supermercado`, `consultorio`, `oficinamecanica`, `obra`, `equipe`). Com `:maquete` (`"escritorio:maquete"`), a sala aparece de cima, girando; não vale para os lugares ao ar livre.
- **Outros fundos:** cenários `datacenter`, `rack`, `portas`, `mesa`, `bancada`, `sala`, `teto`, `eletrica`, `simbolos`, `blocos`, `cinema`, `cidade`, `oficina`, `assistente`; animados `ondas`, `conexoes`, `piso`, `circuito`, `pontos`, `hexagonos`, `chuva`, `relevo`, `feixes`, `orbitas`. Sem `fundo`, o script escolhe um animado que está há mais tempo sem aparecer.
- **Objetos (`objeto`):** mais de 300 em 3D: componentes (`placamae`, `processador`, `placavideo`, `memoria`, `gabinete`), rede (`fibra`, `conector`, `rackcheio`, `satelite`), casa (`assistentevoz`, `lampada`, `portainteligente`), cidade, comércio, saúde e indústria, a `armadura` e o `robo` da NEO TECH, e 1.512 símbolos em 3D (`python scripts/acervo.py simbolos robot money`, palavras em inglês). Evite logotipo de outra empresa, salvo se ele falar dela.
- **Contar uma história:** a emoção acompanha a fala (problema, dúvida, solução, comemoração), com a mesma pessoa mudando de estado e de lugar. Nunca duas cenas seguidas com o mesmo ambiente ou a mesma ação. Alterne também o plano: tela em close, pessoa em `medio`, lugar em `vitrine`.
- **Projeto de verdade:** arquivo `.neo` salvo no NEO Planner entra como `fundo` (coloque na pasta do vídeo e use o nome, também com `:maquete`). Se for de cliente, confirme com Davi que pode aparecer.
- **`foto`:** as prontas (`python scripts/acervo.py fotos historico.json` mostra as livres) valem para um vídeo só. Para mais, `python scripts/fotos.py pasta "server room"` baixa fotos de uso livre, sem chave; olhe `fotos.jpg` e use só as boas, sem marca nem rosto em destaque. Se a internet estiver bloqueada, siga sem elas.
- **Crédito:** cena com imagem de terceiro de uso permitido leva `"credito": "autor, fonte, licença"`, que aparece pequeno embaixo da legenda. É obrigatório quando a licença pede.
- **Criações próprias da NEO TECH:** quando o assunto lembrar filme, herói ou ficção, use as nossas. `armadura` (cerâmica branca, visor panorâmico, chip no peito) e `robo` (o assistente com rosto de tela) servem como `objeto`; os fundos `oficina` (a armadura se monta peça por peça) e `assistente` (o robô na mesa) ficam melhores no modelo `vitrine`. Se o tema pedir outra coisa, crie um modelo original com o mesmo padrão de cores.
- **O que pode vir da internet:** foto ou vídeo em domínio público, CC0 ou licença que permita uso comercial e edição (CC BY, com crédito). Aparecer no Google Imagens, durar poucos segundos ou ter a fonte escrita não libera o uso. Na dúvida sobre a licença, não use.
- **Personagem, filme, série, jogo ou marca famosa:** não use foto, trecho, desenho nem versão parecida, mesmo com crédito, porque crédito não é autorização. Ele pode ser citado na fala e na legenda; na tela, use cenas originais sobre a ideia. Se Davi tiver autorização por escrito ou material de imprensa que permita uso comercial, peça os termos antes.
- **Material dele:** imagem que Davi mandar vai na pasta do vídeo e entra pelo nome do arquivo.
- Antes de editar, confira as escolhas: `python scripts/acervo.py ver escolhas.jpg mulher:ideia notebook supermercado`.

## Nada repetido

`historico.json` guarda o que cada vídeo usou. Ele mora na pasta conectada do computador, em `videos-neo-tech/historico.json`, junto com `fotos-usadas.json`. Traga os dois antes de editar, deixe-os na pasta que contém as pastas dos vídeos e devolva os dois no fim. Sem o computador, use a cópia desta conversa e entregue o `historico.json` junto com o vídeo; se não houver nenhuma, siga e avise que não deu para comparar com os anteriores.

São 2 ou 3 vídeos por semana: antes de escolher, leia no histórico os ambientes e as ações dos últimos 12 vídeos e prefira os que não aparecem. O script recusa foto já usada e avisa quando um símbolo ou ambiente saiu há pouco: troque por outro que diga o mesmo. Um símbolo não se repete dentro do vídeo sem motivo.

Fonte, cores, logo no alto e a área que o Instagram cobre com botões: o script cuida.

## Legenda do post

Curta, até 300 letras. Primeira frase de impacto, até 80 letras, sozinha na linha e verdadeira. Depois uma ou duas frases de curiosidade, um convite só e de 3 a 5 hashtags.

## Limites

- Precisa de fala audível, dele. Barulho forte ou várias pessoas falando ao mesmo tempo pioram a transcrição: avise.
- Não recria trecho mal gravado, não troca voz nem rosto e não publica no Instagram.
- Painel é ilustração do que ele fala: não ponha número, preço, prazo ou resultado que ele não disse. Não invente dado, cliente ou depoimento em texto na tela.
