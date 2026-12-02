"""Deterministic procedural texture maps, not crops of the supplied photograph."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'public/assets/interior'
OUT.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(219)
N=1536

def field(scale):
    a=rng.random((scale,scale)).astype('float32')
    return np.asarray(Image.fromarray(a).resize((N,N),Image.Resampling.BICUBIC)).copy()

noise=field(5)*.55+field(17)*.27+field(63)*.13+field(200)*.05
x,y=np.meshgrid(np.linspace(0,1,N),np.linspace(0,1,N))
vein=np.zeros((N,N))
for k,level in enumerate([-.12,.13,.46,.72,1.06,1.4]):
    warped=y+.62*x+.007*np.sin(x*80+k*.3)+.075*(noise-.5)
    width=.0006+.0025*field(27)
    distance=np.abs(warped-level)
    main=np.exp(-(distance/width)**2)
    cloudy=np.exp(-(distance/(width*4))**2)
    vein=np.maximum(vein,main*(.35+.5*field(23))+cloudy*.13)
base=.85+(noise-.5)*.15
marble=np.stack([base-vein*.57,base-vein*.58,base-vein*.58],axis=-1)
stone=.48+.12*(noise-.5)+.035*(field(180)-.5)
wood=.20+.045*np.sin(70*x+noise*9)+.03*(field(90)-.5)
outputs={'marble-color.png':np.clip(marble,0,1),'marble-rough.png':.23+.10*noise,
'floor-color.png':np.stack([stone*1.02,stone,stone*.95],axis=-1),'floor-rough.png':.65+.13*noise,
'wood-color.png':np.stack([wood*1.5,wood*.82,wood*.43],axis=-1)}
receipt={'method':'Seeded multiscale fields and domain-warped veins; no source-photo pixels','seed':219,'maps':{}}
for name,data in outputs.items():
    a=np.uint8(np.clip(data,0,1)*255)
    Image.fromarray(a).save(OUT/name)
    receipt['maps'][name]={'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest(),'size':[N,N],'min':int(a.min()),'max':int(a.max()),'mean':float(a.mean()),'std':float(a.std())}
(ROOT/'analysis/texture-provenance.json').write_text(json.dumps(receipt,indent=2))
