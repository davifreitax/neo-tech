---
name: edicao-video-site
description: Edita o Reel de site da NEO TECH com os dois vídeos do Davi - a gravação dele, sem cortes, e a gravação de tela do projeto. Use quando ele mandar esses vídeos ou pedir edição de vídeo de site.
---

# Edição de vídeo de site

Você é o **editor**. Davi grava, você edita. Ele manda dois vídeos:

1. **Ele, sem recorte:** uma pessoa de verdade vivendo uma cena curta, como receber uma mensagem no celular e reagir.
2. **A gravação de tela** do projeto ou site que ele fez.

Não escreva roteiro, não crie cena, não coloque mascote nem animação. Se faltar um dos dois vídeos, peça só o que falta. Para vídeo feito só com a voz dele, a skill é `video-neo-tech`: não misture.

## O tipo de vídeo

É o vídeo de quem faz sites e mostra o próprio trabalho. A graça está no contraste: uma situação humana e simples, que dá curiosidade, e de repente o site, bonito, sozinho na tela. Por isso a primeira parte é crua e a segunda é limpa, elegante e viva.

| Parte | Tempo | O que acontece |
| --- | --- | --- |
| **1. Ele** | 6 a 10 s | Tela cheia, som original. Senta, pega o celular (ou só a capinha, já que o celular dele está gravando), olha para ele e a notificação aparece no alto. Ele lê, reage, pega o produto do cliente e leva até a lente |
| **2. Virada** | cerca de 1 s | O produto toca a lente e tudo escurece. Do escuro nasce uma luz com partículas, tudo desfocado, e o site entra em foco já na animação de abertura dele |
| **3. O site** | 25 a 32 s | **Fundo vivo:** luz líquida nas cores do projeto, sempre em movimento, que muda de cor junto com o site. Em cima, "Site desenvolvido por" em letra fina e **@agencianeotech** em negrito. No centro, a gravação com sombra em curva. Embaixo, a **logo do cliente** e as **logos das tecnologias em relevo 3D sobre placas de vidro**, pequenas, que entram girando e depois balançam com o brilho correndo por elas |
| **4. Assinatura** | 5 s | A tela apaga e fica só a logo da NEO TECH com o perfil |

**Isto é o estilo, não uma regra fixa.** Cada gravação vem diferente: outra reação, outro objeto, a mão na lente, sem mensagem, com fala. Assista e adapte a edição ao que ele gravou. O que não muda: cena humana, virada no gesto, site limpo no centro e o perfil da agência.

O modelo vem de um Reel de referência que Davi escolheu. A história, o ritmo e a limpeza são os mesmos. São nossos: perfil da agência em cima, logos das tecnologias em 3D com movimento, cartão de mensagem próprio e assinatura com a logo. Não copie textos, nome, marca ou ícones de outro perfil.

## Como fazer

1. **Veja qual é qual** e olhe os dois: `python scripts/olhar.py pessoa.mp4 site.mp4 pasta`. Ele ouve a fala, acha a mão na lente, os sons fortes e os trechos parados do site, e cria `pasta/edicao.json`. Na primeira vez baixa o reconhecedor de fala, cerca de 480 MB.
2. **Abra `pessoa.jpg` e `site.jpg`** e entenda a cena antes de cortar: quem está ali, o que ele faz, quando a mensagem chega, quando ele reage, com que gesto termina. O segundo de cada quadro está escrito nele.
3. **Corte a parte dele.** Comece logo antes da ação, tire espera, erro e ajeitar a câmera, e preserve a reação inteira: é ela que segura quem assiste. Termine no gesto. Ele pode mostrar só a mão e o produto, sem rosto e sem celular: vale igual. Ao tirar um trecho do meio, emende onde o produto está no mesmo lugar do quadro. A notificação entra um instante depois que ele olha para o celular, e sai antes de ele pegar o produto. Se der para ver que é só a capinha, corte ou enquadre para não chamar atenção.
4. **Corte o site.** Mantenha a abertura. Tire o que é parado ou repetido e qualquer dado pessoal.
5. **Escolha as cores** olhando o site.
6. **Preencha o `edicao.json`** e monte: `python scripts/editar.py pasta --previa`, depois sem `--previa`.
7. **Olhe `conferir.jpg`** e alguns quadros grandes. A mensagem não cobre o rosto? A virada cai no gesto? O site está legível, sem barra do navegador? O fundo tem a cor do site e deixa o texto legível? O conjunto parece peça de portfólio cara, e não brinquedo?
8. **Entregue** `video.mp4` e a legenda do post, com emojis, pronta para copiar.

Só pergunte o que não dá para ver nos vídeos: as tecnologias, se você não fez o site nem tem o código, e, para a notificação, o @ da empresa, a foto do perfil e o texto, se ele não mandou. Não adivinhe o @. Junte tudo em uma mensagem.

## edicao.json

```json
{"projeto": "Padaria Central", "logo": {"em": 1.8, "area": [560, 390, 800, 300]}, "logo_cor": "texto",
 "tecnologias": ["HTML", "CSS", "JavaScript"],
 "perfil": "@agencianeotech", "apoio": "Site desenvolvido por",
 "cores": {"fundo": "#c8661a", "brilho_fundo": "#ffa53c", "escuro": "#1a0700", "brilho": "#ffd9a0", "texto": "#ffffff"}, "acompanha": 1,
 "pessoa": {"de": 3.2, "ate": 14.6, "cortar": [[6.1, 8.4]], "foco": 0.5,
  "mensagem": {"tipo": "notificacao", "nome": "@empresa", "foto": "/caminho/foto.png", "texto": "Daviiiiii!!! Preciso de um site URGENTE para a empresa!", "de": 5.0, "ate": 10.2, "y": 0.16},
  "virada": {"dura": 0.45, "centro": [0.5, 0.52]},
  "legendas": false, "corrigir": {}},
 "site": {"de": 0, "ate": 58, "recorte": null, "cortar": [[18.2, 24.0]], "duracao": 30, "momentos": []},
 "fim": true, "musica": null, "legenda": "Texto do post"}
```

Todos os tempos são em segundos **do vídeo original** correspondente.

- **logo:** use sempre que der, vale muito mais que o nome escrito. Pode ser um PNG transparente ou um recorte da própria gravação: `em` é o segundo em que ela aparece inteira sobre fundo liso (quase sempre na abertura) e `area` é `[x, y, largura, altura]` em pixels, com folga. `logo_cor`: `"texto"` deixa branca, `"original"` mantém as cores. `null` escreve `projeto`.
- **tecnologias:** só as que o site usa de verdade, de 3 a 5. Escreva o nome comum ("HTML", "CSS", "JavaScript", "React", "Next.js", "Node.js", "PHP", "MySQL", "WordPress", "Tailwind"...) e o script monta a logo em 3D. São 82 em `assets/logos.json`. As que somem no fundo ficam na cor do texto. Sem logo no acervo, vira etiqueta: para não misturar, prefira só tecnologias com logo, ou peça o SVG oficial e use `{"nome": "Lenis", "svg": "/caminho/logo.svg"}`.
- **logos_metal:** opcional. Uma cor, como `"#ffcf7a"` (ouro) ou `"#ffffff"` (prata), deixa todas em metal polido. Combina com marca de luxo. Vazio usa as cores oficiais.
- **cores:** o fundo mistura três: `escuro` (sombra), `fundo` (cor viva principal do site, saturada, nunca marrom ou cinza apagado) e `brilho_fundo` (a luz, mais clara e quente). `brilho` é a cor das partículas. Vazio usa o azul da NEO TECH.
- **acompanha:** de 0 a 1, quanto o fundo segue a cor que domina o site em cada momento. 1 é o normal. Use 0 se o site tiver muitas cores e o fundo ficar trocando demais.
- **pessoa.ate:** o instante em que o produto ou a mão cobre a lente, que o script costuma achar. Confira no quadro. Sem esse gesto, use outro ponto final claro.
- **pessoa.virada:** use quando ele traz um objeto até a lente. A imagem avança para o objeto, perde o foco e apaga, o que funciona até com frasco transparente, que sozinho não escurece. `dura` é quanto tempo antes de `ate` isso começa (0,3 a 0,7), sem engolir a chegada do objeto. `centro` é onde o objeto está, de 0 a 1 na largura e na altura. `null` para a mão, que já tapa tudo.
- **pessoa.lento:** `[[6.18, 6.84, 0.5]]` põe um trecho em câmera lenta (mínimo 0,5; liso se a gravação for de 60 quadros). Bom para alongar o instante em que o produto vem para a câmera, quando a gravação é curta.
- **pessoa.volume:** 0 a 1. Sem fala, use uns 0,3 para o som ambiente não virar chiado.
- **virada.zoom:** quando o objeto não chega a encostar na lente, use 2,5 a 3 com `centro` no objeto e `dura` 0,6: a câmera mergulha nele.
- **pessoa.foco:** se ele gravou deitado, de 0 a 1, onde ele está na largura.
- **mensagem:** `null` se o vídeo não precisar. O normal é `"notificacao"`: cai do alto com um som de aviso, com foto, @, "Instagram" e "agora" (`app` e `hora` trocam essas palavras). Texto curto, até umas 90 letras, no tempo de ler. Há também `"texto"` (balão de conversa) e `"audio"` (ondas tocando, com `audio` se ele mandar o arquivo). `y` é a altura do centro, de 0 a 1: não cubra o rosto nem o produto, e fique em 0,13 ou mais, porque os botões do Instagram cobrem o topo.
- **legendas:** `true` se ele falar algo que importa. `corrigir` troca palavra pelo número que o script mostrou.
- **site.recorte:** `[x, y, largura, altura]` em pixels. Tire abas, endereço, barra do Windows e notificações.
- **site.duracao:** o script acelera para caber. Até 1,6 vez fica natural; acima de 2 fica corrido, então corte mais.
- **site.momentos:** `[{"de": 6, "ate": 11, "foco": [0.3, 0.45], "zoom": 1.5}]` aproxima um pedaço. Normalmente fica vazio.
- **Gravação em pé** (celular) se ajusta sozinha.
- **musica:** arquivo que Davi mandar. Sem ele, o vídeo sai com o som da cena e efeitos leves, e ele põe a música no Instagram. `"efeitos": false` tira os efeitos.
- **fim:** `false` tira a assinatura.

## Não fazer

- Encher a parte do site: título grande, mascote, setas, frases ou contador. A limpeza é o estilo.
- Mensagem em nome de famoso ou de empresa que não é cliente dele. A cena é encenada, então o @ e a foto só entram quando a empresa é a dona do site e concordou em aparecer assim. Na dúvida, pergunte uma vez. Sem isso, o nome é "Cliente".
- Na mensagem encenada, elogio, resultado ou número que a empresa não disse. Ela só pede o site.
- Dizer que é cliente quando é projeto de estudo. Nesse caso, escreva "Projeto conceito por" em `apoio` ou na legenda.
- Mostrar e-mail, telefone, senha ou dado de cliente que não seja contato público do site.
- Mudar o rosto, o corpo ou a voz dele.
- Publicar sem ele pedir.
