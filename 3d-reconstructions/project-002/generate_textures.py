"""Deterministic blond parquet PBR maps; no external image assets."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
W=Path(__file__).resolve().parent;A=W/'public/assets/interior';A.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(4025);n=1024
y,x=np.mgrid[0:n,0:n]/n
row=(y*12).astype(int);stagger=(row%3)/3
plank=np.floor(x*2+stagger).astype(int)
variation=rng.uniform(-.065,.065,(12,4))[row,plank]
grain=.018*np.sin(y*2200+np.sin(x*18)*3)+.015*np.sin(y*930+np.sin(x*12)*6)+rng.normal(0,.007,(n,n))
joints=(np.mod(y*12,1)<.012)|(np.mod(x*2+stagger,1)<.003)
base=np.array([.69,.50,.29])[None,None,:]+variation[...,None]+grain[...,None]
base[joints]*=.63
rough=np.clip(.52+grain*1.8+variation*.5,.3,.8);rough[joints]=.83
Image.fromarray(np.uint8(np.clip(base,0,1)*255)).save(A/'oak-color.png')
Image.fromarray(np.uint8(rough*255)).save(A/'oak-rough.png')
height=grain*.25; height[joints]-=.035
dy,dx=np.gradient(height)
norm=np.stack([-dx*5,-dy*5,np.ones_like(x)],axis=-1);norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
Image.fromarray(np.uint8((norm*.5+.5)*255)).save(A/'oak-normal.png')
receipt={'method':'Local deterministic procedural blond parquet, 2.4 m repeating tile, 12 boards; not recovered source texture.','seed':4025,'files':[{'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in A.glob('oak-*.png')]}
(W/'analysis/texture-provenance.json').write_text(json.dumps(receipt,indent=2)+'\n')
