import pymupdf,sys,functools
import numpy as np
from PIL import Image
R0='/home/user/bigtreetech/'
for n,f,W in (('tft35_frente','bigtreetech-tft35-v3.0/Hardware/TFT35 V3.0-BOT.pdf',110),('tft35_tras','bigtreetech-tft35-v3.0/Hardware/TFT35 V3.0-TOP.pdf',110),('tft24_frente','bigtreetech-tft24-v1.1/Hardware/TFT24-V1.1BOT.pdf',105),('tft24_tras','bigtreetech-tft24-v1.1/Hardware/TFT24-V1.1TOP.pdf',105)):
    p=pymupdf.open(R0+f)[0]
    pur=[d['rect'] for d in p.get_drawings() if d['color'] and abs(d['color'][0]-.5)<.1 and d['color'][1]<.1 and d['color'][2]>.4]
    R=functools.reduce(lambda a,b:a|b,pur);z=2200/R.width
    px=p.get_pixmap(matrix=pymupdf.Matrix(z,z),clip=R)
    a=np.frombuffer(px.samples,np.uint8).reshape(px.h,px.w,3).astype(float)
    print(n,px.w,px.h,'alt',R.height*W/R.width)
    Image.fromarray(a.astype(np.uint8)).save(n+'_raw.png')
    sat=255-a.min(2); cov=np.clip(sat/130,0,1)
    r,g,b=a[...,0],a[...,1],a[...,2]
    if 'frente' in n: pad=(r-g>20); 
    else: pad=(r>g+40)
    vio=(r-g>60)&(b-g>60)
    silk=np.array([232,232,232.]);gold=np.array([200,168,90.]) ;blk=np.array([14,14,15.])
    col=np.where(pad[...,None],gold,silk); cov=np.where(vio,0,cov)[...,None]
    Image.fromarray((blk*(1-cov)+col*cov).astype(np.uint8)).save(n+'.png')
