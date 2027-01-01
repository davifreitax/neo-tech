# Gravar o vídeo do site

A gravação não captura a tela em tempo real: ela controla o relógio da página, avança 1/30 s, fotografa e repete. O vídeo sai liso mesmo em máquina lenta. Conte uns 4 a 8 minutos por vídeo de 1 minuto.

```bash
python3 filmar.py pasta desktop --ensaio   # folha de contato, rápido
python3 filmar.py pasta desktop            # 1920 x 1080
python3 filmar.py pasta celular            # 1080 x 1920
```

Rode a versão final em segundo plano e acompanhe. Ela pode passar do limite de um comando.

## roteiro.json

```json
{
 "desktop":[
  {"espera":5.2},
  {"cursor":true},{"mouse":"#gesto","em":0.7},{"clica":true},{"cursor":false},{"espera":1.2},
  {"rola":"#destaques","p":0.12,"em":1.9},{"espera":1},
  {"rola":"#catalogo","mais":0.1,"em":2},
  {"rola":"fim","em":1.5},{"espera":1.8}
 ],
 "celular":[]
}
```

- `rola`: seletor ou `"fim"`. `p` é a posição dentro de uma seção presa (0 a 1). `mais` soma telas a partir do começo da seção.
- `mouse`: leva o cursor (ou o dedo) até o elemento. `dx` e `dy` deslocam em fração da tela.
- `clica`, `digita` (texto no campo focado), `cursor` (mostra ou esconde), `espera` (segundos).
- `celular` vazio usa o roteiro do desktop.

## Som do vídeo

Cada `toca()` da página fica anotado com o instante exato, e `filmar.py` monta a trilha sozinho, com o ponto forte do som em cima do movimento. Os sons são gerados na hora, sem arquivo de terceiros. Coloque `toca()` em toda troca de item, abertura, clique e chegada do protagonista: movimento mudo parece inacabado. `--mudo` grava sem som, para quem vai pôr música ou narração.

## Direção

- De 45 a 65 segundos. Abertura, gesto, destaques, catálogo com um filtro e uma compra, história, convite, marca final.
- Pare 0,8 a 1,2 s depois de cada chegada. Rolar sem parar não deixa ver nada.
- Mostre pelo menos uma ação completa (filtrar, abrir, adicionar, ver a sacola).
- Não clique em link que abre outro site.

## O que a página precisa ter

- `window.__pronto`: promessa que termina quando letras e cenas carregaram.
- Com `window.__REC`, sem Lenis: a gravação controla a rolagem.
- Todo movimento pelo relógio do navegador (GSAP, `requestAnimationFrame`, transições CSS). Vídeo e GIF dentro da página não obedecem.

## Problemas conhecidos

- Largura ímpar derruba o codificador: no celular são 405 x 720 com escala 8/3, que dá 1080 x 1920.
- Cursor some atrás de janela modal: o script o recoloca na camada do topo depois de cada clique.
- Sem placa de vídeo, o WebGL roda por software. Funciona; só é mais lento.
- Confira a folha de contato do vídeo final, não só a do ensaio.
