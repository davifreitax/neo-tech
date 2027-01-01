#!/usr/bin/env python3
"""montar.py PASTA : junta tudo em um .html. Use {{img:arquivo}} em html, css ou js; {{logo.w}} {{logo.h}} {{logo.d}} se houver assets/logo.json."""
import sys,json,base64,re,subprocess,pathlib,mimetypes
p=pathlib.Path(sys.argv[1]).resolve(); C=json.load(open(p/'site.json'))
def uri(f):
    f=p/f; m={'.webp':'image/webp','.woff2':'font/woff2','.svg':'image/svg+xml'}.get(f.suffix) or mimetypes.guess_type(f.name)[0]
    return f'data:{m};base64,'+base64.b64encode(f.read_bytes()).decode()
fontes=''.join(f"@font-face{{font-family:'{x['familia']}';font-style:{x.get('estilo','normal')};font-weight:{x.get('peso','100 900')};font-display:swap;src:url({uri('node_modules/'+x['arquivo'])}) format('woff2')}}" for x in C.get('fontes',[]))
js=subprocess.check_output(['npx','esbuild','src/main.js','--bundle','--minify','--format=esm','--target=es2020'],cwd=p,text=True).replace('</script','<\\/script')
h=(p/'src/index.html').read_text().replace('/*FONTES*/',fontes).replace('/*CSS*/',(p/'src/style.css').read_text()).replace('/*JS*/',js)
h=re.sub(r'\{\{img:([^}]+)\}\}',lambda m:uri('assets/'+m[1]),h)
if (p/'assets/logo.json').exists():
    for k,v in json.load(open(p/'assets/logo.json')).items(): h=h.replace('{{logo.%s}}'%k,str(v))
sobra=re.findall(r'\{\{[^}]{1,40}\}\}',h)
if sobra: print('AVISO, marcador sem valor:',set(sobra))
o=p/C.get('saida','site.html'); o.write_text(h); print(o,len(h)//1024,'KB')
