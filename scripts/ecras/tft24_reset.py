# O RESET da folha TFT24-V1.1BOT esta fora do sitio; a folha de cotas e a fotografia da placa real concordam entre si. Copia esse canto da folha de cotas.
import pymupdf,functools,numpy as np
from PIL import Image
p=pymupdf.open('/home/user/bigtreetech/bigtreetech-tft24-v1.1/Hardware/BIGTREETECH-TFT24-V1.1BOT-SIZE.pdf')[0]
pur=[d['rect'] for d in p.get_drawings() if d['color'] and abs(d['color'][0]-.5)<.1 and d['color'][1]<.1 and d['color'][2]>.4]
R=functools.reduce(lambda a,b:a|b,pur);z=2201/R.width
px=p.get_pixmap(matrix=pymupdf.Matrix(z,z),clip=R);a=np.frombuffer(px.samples,np.uint8).reshape(px.h,px.w,3).astype(float)
cov=np.clip((255-a.min(2))/130,0,1)[...,None];pad=(a[...,0]-a[...,1]>20)[...,None]
s=(np.array([14,14,15.])*(1-cov)+np.where(pad,[200,168,90.],[232,232,232.])*cov).astype(np.uint8)
im=Image.open('/root/w/tft24_frente.png');k=2201/105;f=lambda *m:[int(v*k) for v in m]
im.paste((14,14,15),f(85.5,36,104,46)) ;src=Image.fromarray(s)
for b in ((85.2,36.9,97.6,45.6),): im.paste(src.crop(f(*b)),f(*b)[:2])
from PIL import ImageDraw
d=ImageDraw.Draw(im);d.ellipse(f(102.47-2.0,43.56-2.0,102.47+2.0,43.56+2.0),fill=(200,168,90));im.save('/root/w/tft24_frente.png')
im.crop(f(75,20,105,45.9)).save('/root/w/rst.png')
