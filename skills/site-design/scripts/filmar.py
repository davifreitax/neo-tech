#!/usr/bin/env python3
"""filmar.py PASTA desktop|celular [--ensaio] [--mudo] : grava roteiro.json em MP4 a 30 quadros por segundo, com o som de cada movimento."""
import sys,math,io; from rec import *
from PIL import Image
pasta,modo=sys.argv[1:3]; ens='--ensaio' in sys.argv; M=modo=='celular'; R=json.load(open(os.path.join(pasta,'roteiro.json'))); passos=R.get(modo) or R['desktop']
arq=arquivo(pasta); out=arq.rsplit('.',1)[0]+f'-{modo}.mp4'; tmp=out[:-4]+'.parcial.mp4'
W,H,D=(405,720,1080/405) if M else (1920,1080,1); E=lambda t:.5-.5*math.cos(math.pi*t)
with sync_playwright() as p:
    br=launch(p); pg=page(br,arq,W,H,D,M); cdp=pg.context.new_cdp_session(pg); pg.evaluate(CUR)
    if M: pg.evaluate("__cur.innerHTML='';__cur.style.cssText+=';width:44px;height:44px;border-radius:50%;background:#fff9;margin:-22px 0 0 -22px'")
    ff=None if ens else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-color_range','tv','-vf','scale=out_range=tv','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    S=dict(n=0,x=W*.7,y=H*.75,o=0.); am=[]
    def frame(y=None):
        S['n']+=1; pg.evaluate(f"__cur.style.transform='translate({S['x']}px,{S['y']}px)';__cur.style.opacity={S['o']};"+(f'scrollTo(0,{y});' if y is not None else '')+'__step(33.3333)')
        if ens and S['n']%40:
            if S['n']%6==0: pg.wait_for_timeout(18)
            return
        d=pg.screenshot(type='jpeg',quality=92,scale='device',animations='allow') if M else base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'jpeg','quality':92})['data'])
        am.append(Image.open(io.BytesIO(d)).resize((160,284) if M else (384,216))) if S['n']%40==0 else None
        if ff: ff.stdin.write(d)
    n=lambda s:max(1,round(s*30))
    for a in passos:
        t=a.get('em',.8)
        if 'espera' in a: [frame() for _ in range(n(a['espera']))]
        elif 'cursor' in a:
            o=S['o']
            for i in range(6): S['o']=o+((.95 if a['cursor'] else 0)-o)*(i+1)/6; frame()
        elif 'rola' in a:
            y0=pg.evaluate('scrollY'); y1=pg.evaluate('document.documentElement.scrollHeight-innerHeight') if a['rola']=='fim' else pg.evaluate("([s,p,m])=>{const e=document.querySelector(s);if(!e)throw Error('Não achei '+s);return e.getBoundingClientRect().top+scrollY+(p||0)*(e.offsetHeight-innerHeight)+(m||0)*innerHeight}",[a['rola'],a.get('p'),a.get('mais')])
            for i in range(n(t)): frame(y0+(y1-y0)*E((i+1)/n(t)))
        elif 'mouse' in a:
            b=pg.evaluate("s=>{const e=document.querySelector(s);if(!e)throw Error('Não achei '+s);const r=e.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}",a['mouse']); x0,y0=S['x'],S['y']; bx,by=b[0]+a.get('dx',0)*W,b[1]+a.get('dy',0)*H
            if not(0<=bx<=W and 0<=by<=H): print('AVISO: fora da tela:',a)
            for i in range(n(t)):
                k=E((i+1)/n(t)); S['x']=x0+(bx-x0)*k; S['y']=y0+(by-y0)*k
                if not M: pg.mouse.move(S['x'],S['y'])
                frame()
        elif a.get('clica'):
            (pg.touchscreen.tap if M else pg.mouse.click)(S['x'],S['y']); pg.evaluate('__cur.hidePopover();__cur.showPopover()'); frame()
        elif 'digita' in a:
            for ch in a['digita']: pg.keyboard.type(ch); [frame() for _ in range(3)]
    ev=pg.evaluate('window.__sons||[]'); print(len(ev),'sons anotados')
    k=12 if M else 5; w,h=am[0].size; f=Image.new('RGB',(k*(w+4),-(-len(am)//k)*(h+4)))
    for i,x in enumerate(am): f.paste(x,((i%k)*(w+4),i//k*(h+4)))
    c=os.path.join(pasta,f'contato-{modo}.jpg'); f.save(c); print(c,f'{S["n"]/30:.1f} s')
    if ff:
        ff.stdin.close()
        if ff.wait()==0:
            if ev and '--mudo' not in sys.argv:
                from sons import trilha
                a=tmp[:-4]+'.wav'; trilha(ev,S['n']/30,a); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-i',a,'-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True); os.remove(a); os.remove(tmp)
            else: os.replace(tmp,out)
            print(out,os.path.getsize(out)//2**20,'MB')
        else: sys.exit('ffmpeg falhou')
