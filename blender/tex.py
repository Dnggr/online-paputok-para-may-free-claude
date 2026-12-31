import numpy as np;from PIL import Image,ImageFilter
S='./blender/'
for w,mx in(('street',4),('road',4)):
    a=np.clip(np.load(S+f'lm_{w}.npy')/mx,0,1);print(w,a.mean());a=np.where(a<.0031308,a*12.92,1.055*a**(1/2.4)-.055);im=Image.fromarray((a*255+.5).astype(np.uint8));im=im.filter(ImageFilter.MedianFilter(3));im.save(S+f'lm_{w}.webp',quality=86,method=6)
for n in('tatay','nanay','lolo','tita','bata','bata2'):Image.open(S+f'tex_{n}.png').save(S+f'tex_{n}.webp',quality=82,alpha_quality=80,method=6)
