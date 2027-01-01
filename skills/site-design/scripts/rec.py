"""Relógio controlado: a página só anda quando __step(ms) é chamado. Usado por quadros.py e filmar.py."""
import sys,os,time,json,subprocess,base64
from playwright.sync_api import sync_playwright
CLOCK='''(()=>{window.__REC=1;let now=0;const cbs=new Map();let id=0;const D0=1.7e12;
Date.now=()=>D0+now;performance.now=()=>now;
window.requestAnimationFrame=f=>{cbs.set(++id,f);return id};window.cancelAnimationFrame=i=>cbs.delete(i);
const tms=new Map();let ti=1e6;window.setTimeout=(f,d=0,...a)=>{tms.set(++ti,[now+(d||0),f,a]);return ti};window.clearTimeout=i=>tms.delete(i);
window.__step=dt=>{now+=dt;for(const[k,[t,f,a]]of[...tms])if(t<=now){tms.delete(k);typeof f=='function'&&f(...a)}
 const l=[...cbs.values()];cbs.clear();for(const f of l)f(now);
 for(const a of document.getAnimations()){if(a.playState=='running'&&!a.__v){a.pause();a.__v=1;a.__t=0;try{a.currentTime=0}catch(e){}}if(a.__v){a.__t+=dt;const e=a.effect.getComputedTiming().endTime;if(a.__t>=e){try{a.finish()}catch(x){}}else a.currentTime=a.__t}}}})()'''
CUR='''(()=>{const c=document.createElement('div');c.id='cur';c.style.cssText='position:fixed;z-index:2147483647;left:0;top:0;width:34px;height:34px;pointer-events:none;opacity:0;filter:drop-shadow(0 2px 5px #0009)';c.innerHTML='<svg viewBox="0 0 24 24"><path d="M4 2l15 11-7 1.2L8.4 21z" fill="#fff" stroke="#1a0e05" stroke-width="1.2"/></svg>';c.popover='manual';c.style.margin=0;c.style.border=0;c.style.padding=0;c.style.background='none';c.style.overflow='visible';document.body.append(c);c.showPopover();window.__cur=c})()'''
CHROME=next((c for c in('/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser') if os.path.exists(c)),None)
def launch(p): return p.chromium.launch(executable_path=CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars'])
def arquivo(pasta): return os.path.join(os.path.abspath(pasta),json.load(open(os.path.join(pasta,'site.json'))).get('saida','site.html'))
def page(br,arq,w,h,dpr=1,mobile=False):
    cx=br.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,is_mobile=mobile,has_touch=mobile); cx.add_init_script(CLOCK); pg=cx.new_page()
    pg.on('pageerror',lambda e:print('ERRO NA PÁGINA:',e)); pg.on('console',lambda m:m.type=='error' and print('CONSOLE:',m.text[:300]))
    pg.goto('file://'+arq); pg.wait_for_function('window.__pronto',polling=100); pg.evaluate('async()=>{await window.__pronto}'); return pg
