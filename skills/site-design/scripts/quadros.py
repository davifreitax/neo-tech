#!/usr/bin/env python3
"""quadros.py PASTA [desktop|celular] : fotos da abertura e de cada seção, em PASTA/quadros."""
import sys,pathlib; from rec import *
from PIL import Image
pasta=sys.argv[1]; modos=sys.argv[2:] or ['desktop','celular']; out=pathlib.Path(pasta)/'quadros'; out.mkdir(exist_ok=True)
def anda(pg,s):
    pg.evaluate('window.__SKIP=1')
    for i in range(int(s*30)):
        pg.evaluate('__step(33.333)')
        if i%15==0: pg.wait_for_timeout(16)
    pg.evaluate('window.__SKIP=0;__step(33.333)')
with sync_playwright() as p:
    br=launch(p)
    for m in modos:
        c=m=='celular'; pg=page(br,arquivo(pasta),*((412,732,2,True) if c else (1920,1080,1))); fs=[]
        def foto(n):
            f=out/f'{m}-{len(fs):02d}-{n}.jpg'; pg.screenshot(path=str(f),type='jpeg',quality=86); fs.append(f)
        anda(pg,1.2); foto('abertura'); anda(pg,3); foto('topo'); anda(pg,1.5)
        L=pg.evaluate("[...document.querySelectorAll('main>section,footer')].map((e,i)=>({id:e.id||'s'+i,t:e.getBoundingClientRect().top+scrollY,h:e.offsetHeight}))"); vh=pg.evaluate('innerHeight'); y=pg.evaluate('scrollY')
        for s in L:
            sobra=s['h']-vh; ps=[.12,.5,.9] if sobra>vh*1.2 else [0]
            for q in ps:
                Y=s['t']+max(0,sobra)*q
                for i in range(12): pg.evaluate(f"scrollTo(0,{y+(Y-y)*(i+1)/12});window.__SKIP=1;__step(33)")
                y=Y; pg.wait_for_timeout(120); anda(pg,2.6); foto(f"{s['id']}-{int(q*100)}")
        w=pg.evaluate('[innerWidth,document.documentElement.scrollWidth]'); print(m,len(fs),'quadros','| ERRO: página mais larga que a tela '+str(w) if w[1]>w[0] or (c and w[0]!=412) else '| largura ok')
        t=(240,427) if c else (640,360); k=8 if c else 3; a=Image.new('RGB',(k*(t[0]+6),-(-len(fs)//k)*(t[1]+6)))
        for i,f in enumerate(fs): a.paste(Image.open(f).resize(t),((i%k)*(t[0]+6),i//k*(t[1]+6)))
        a.save(out/f'folha-{m}.jpg'); print(out/f'folha-{m}.jpg')
