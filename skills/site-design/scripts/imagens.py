#!/usr/bin/env python3
"""imagens.py ver A.png B.png ...           resumo de cada arquivo
imagens.py recorta A.png SAIDA.webp [altura]  tira fundo liso, apara e reduz
imagens.py foto A.png SAIDA.webp [largura]    reduz e comprime
imagens.py logo LOGO.png SAIDA.json           vetoriza (precisa de potracer)"""
import sys,json
import numpy as np, cv2
from PIL import Image, ImageOps
def abre(f): return np.array(ImageOps.exif_transpose(Image.open(f)).convert('RGBA'))
def fundo(a):
    b=np.concatenate([a[:3].reshape(-1,4),a[-3:].reshape(-1,4),a[:,:3].reshape(-1,4),a[:,-3:].reshape(-1,4)])
    transp=(b[:,3]<16).mean(); cor=np.median(b[b[:,3]>200][:,:3],axis=0) if (b[:,3]>200).any() else np.zeros(3)
    liso=(np.abs(b[:,:3].astype(int)-cor).max(1)<16).mean()
    return transp,cor.astype(int),liso
def salva(a,f,h=None,w=None):
    i=Image.fromarray(a); 
    if h and i.height>h: i=i.resize((round(i.width*h/i.height),h),Image.LANCZOS)
    if w and i.width>w: i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
    i.save(f,quality=86,method=6); print(f,i.size)
def tira(a):
    transp,cor,liso=fundo(a)
    if transp<.5:
        if liso<.8: print('AVISO: o fundo não é liso; confira o recorte ou use como foto')
        h,w=a.shape[:2]; m=np.zeros((h+2,w+2),np.uint8); im=cv2.cvtColor(a,cv2.COLOR_RGBA2BGR).copy(); im=cv2.copyMakeBorder(im,1,1,1,1,cv2.BORDER_CONSTANT,value=tuple(int(c) for c in cor[::-1])); m=np.zeros((h+4,w+4),np.uint8)
        cv2.floodFill(im,m,(0,0),0,(7,7,7),(7,7,7),4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8))
        fora=m[2:-2,2:-2]; al=255-fora; al=cv2.erode(al,np.ones((3,3),np.uint8)); al=cv2.GaussianBlur(al,(0,0),.8); k=al[...,None]/255.
        rgb=a[...,:3].astype(float); rgb=np.where(k>.02,(rgb-(1-k)*cor)/np.maximum(k,.02),rgb); a=np.dstack([np.clip(rgb,0,255),al]).astype(np.uint8)
    ys,xs=np.where(a[...,3]>12); return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def logo(f,saida):
    try: import potrace
    except ImportError: sys.exit('Instale: pip install --break-system-packages potracer')
    a=abre(f); transp,cor,_=fundo(a)
    v=a[...,3].astype(np.uint8) if transp>.5 else np.clip(np.abs(a[...,:3].astype(int)-cor).max(2),0,255).astype(np.uint8)
    s=max(1,2400/v.shape[1]); v=cv2.GaussianBlur(cv2.resize(v,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC),(0,0),max(.8,s*.5)); _,m=cv2.threshold(v,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    ys,xs=np.where(m); m=m[max(0,ys.min()-4):ys.max()+5,max(0,xs.min()-4):xs.max()+5]; h,w=m.shape
    q=lambda p:f'{p.x:.0f} {p.y:.0f}'; d=[]
    for c in potrace.Bitmap(Image.fromarray(255-m).convert('1')).trace(turdsize=60,opttolerance=.8):
        e='M'+q(c.start_point)
        for g in c.segments: e+=f'L{q(g.c)}L{q(g.end_point)}' if g.is_corner else f'C{q(g.c1)} {q(g.c2)} {q(g.end_point)}'
        d.append(e+'Z')
    json.dump({'w':w,'h':h,'d':' '.join(d)},open(saida,'w')); open(saida.rsplit('.',1)[0]+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><path fill-rule="evenodd" d="{" ".join(d)}"/></svg>')
    print(saida,w,h,len(d),'contornos. Olhe o .svg ao lado do original.')
c,*r=sys.argv[1:] or ['?']
if c=='ver':
    for f in r:
        a=abre(f); t,cor,l=fundo(a); print(f'{f}: {a.shape[1]}x{a.shape[0]}',"transparente" if t>.5 else f"fundo liso rgb{tuple(int(x) for x in cor)}" if l>.8 else "fundo cheio (tratar como foto)","| pequeno para protagonista" if a.shape[0]<1000 else "")
elif c=='recorta': salva(tira(abre(r[0])),r[1],h=int(r[2]) if len(r)>2 else 1600)
elif c=='foto': salva(abre(r[0])[...,:3],r[1],w=int(r[2]) if len(r)>2 else 1600)
elif c=='logo': logo(*r[:2])
else: print(__doc__)
