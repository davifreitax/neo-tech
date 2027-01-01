# Criar cenas e objetos novos em 3D

O Neo e os objetos são feitos no Blender, usado como biblioteca do Python. É gratuito e sem limite; as imagens são da NEO TECH.

```
pip install bpy pillow --break-system-packages     (só se faltar; pede o Python da versão indicada pelo pip)
cd scripts/neo3d
AMOSTRAS=8 python neo3d.py cena NOME teste.png 420   rascunho, uns 5 segundos
AMOSTRAS=24 python neo3d.py cena NOME final.png 1000 final, uns 40 segundos
```

Se o Blender não instalar, use as cenas prontas e avise Davi em uma linha.

## Passo a passo

1. Em `cenas.py`, escreva uma função e acrescente em `CENAS` (ou `OBJETOS`).
2. Renderize o rascunho, **olhe a imagem**, ajuste. Repita.
3. Renderize a final e salve como WebP ao lado do `peca.json`; use o nome do arquivo com extensão no campo `neo`.
4. Se a cena servir para outras peças, avise Davi que ela pode entrar na skill.

## Medidas

O Neo olha para -Y. Chão em z -1.78, centro da cabeça em z 1.6 (largura 2.4), ombros em x ±0.7 e z 0.16.

```python
def mercado():
    neo('feliz', (0, 0, .1), me=P(-1.0, -.42, -.62, 'punho'), md=P(1.3, -1.0, .3, 'segura'), boca='sorriso')
    caixa(1.2, .9, .9, .1, A(), (1.9, -1.1, .3))      # largura, fundo, altura, canto, cor, posição
```

- `neo(olho, cabeca, corpo, me, md, pernas, boca, capa, fone)`
  - olho: normal, feliz, pisca, surpreso, foco, sono, dinheiro, bravo, cima, lado
  - pernas: pe, senta, corre, lotus, voa. Boca: sorriso, aberta, reta. `capa` recebe uma cor. `fone=True` põe o fone.
  - `P(x, y, z, dedos, giro)` é a mão. Dedos: solta, punho, aponta, segura, joia. Sem giro, a mão segue o antebraço.
- Formas: `caixa`, `bola`, `cil` (cilindro ou cone), `rosca`, `tubo`, `linha`, `placa` (contorno com espessura), `texto`, `letra_n`.
- Cores prontas: `A()` azul, `AC()` azul claro, `B()` branco, `ME_()` menta, `PT()` escuro, `OURO()`, `METAL()`. Outra cor: `mat('#rrggbb')`.
- `with grupo(posição, giro, escala):` move tudo o que nasce dentro.

## Cuidados

- Confira as mãos no rascunho: um dedo do meio sozinho vira gesto ofensivo. Para positivo, use sempre `joia`.
- Mantenha azul, branco, marinho e menta. Vermelho só para perda ou alerta; amarelo para dinheiro e ideia.
- Nada de roupa, pose ou objeto que lembre personagem famoso.
