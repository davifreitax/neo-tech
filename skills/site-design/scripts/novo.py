#!/usr/bin/env python3
"""novo.py PASTA : copia a base e instala as bibliotecas."""
import sys,shutil,subprocess,pathlib
p=pathlib.Path(sys.argv[1]).resolve(); base=pathlib.Path(__file__).parent.parent/'assets/base'
if p.exists() and any(p.iterdir()): sys.exit(f'{p} já existe e não está vazia')
shutil.copytree(base,p,dirs_exist_ok=True); (p/'assets').mkdir(exist_ok=True)
subprocess.run(['npm','init','-y'],cwd=p,check=True,stdout=subprocess.DEVNULL)
subprocess.run(['npm','i','--silent','three@0.170.0','gsap@3','lenis@1','esbuild']+sys.argv[2:],cwd=p,check=True)
print('Pronto:',p,'\nLetras: npm i @fontsource-variable/NOME e declare em site.json')
