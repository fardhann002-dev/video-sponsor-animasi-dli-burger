import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, subprocess, os
from PIL import Image
S=ROOT
TL={'t1':[(0,'a1',0),(1.2,'a2',0),(2.4,'b',0),(4.8,'c',0),(8.4,'d',0),(9.6,'e',0.2),(14.4,'f1',0),(16.8,'f2',0),(19.2,'g',0.2),(24,'h',0)],
    't2':[(0,'p1',0),(2,'p2',0),(3.5,'p3',0),(5,'p4',0),(6,'p5',0),(7,'p6',0),(8,'p7',0),(9,'p3',0),(17,'p3',0),(21,'p3',0)]}
which=sys.argv[1]; files=sorted(os.listdir(f'{S}/vid/ov/{which}')); n=len(files); cols=6
W=Image.new('RGB',(cols*300,((n+cols-1)//cols)*533))
def one(k):
    f=files[k]; t=int(f[:-4])/30
    s=[c for c in TL[which] if c[0]<=t+1e-6][-1]; o=min(t-s[0]+s[2],2.2 if s[1] in('p1','p2','p3') else 4.8)
    tmp=f'{S}/vid/look/pk_{which}_{k}.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{o:.2f}','-i',f'{S}/vid/clips/{s[1]}.mov','-frames:v','1','-vf','scale=300:533',tmp])
    if not os.path.exists(tmp): return k,None
    b=Image.open(tmp).convert('RGB'); ov=Image.open(f'{S}/vid/ov/{which}/{f}').convert('RGBA').resize((300,533),Image.LANCZOS)
    b.paste(ov,(0,0),ov); return k,b
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex:
    for k,b in ex.map(one,range(n)):
        if b: W.paste(b,((k%cols)*300,(k//cols)*533))
        else: print('no frame',files[k])
W.save(f'{S}/vid/look/peek_{which}.jpg',quality=88); print(which,n,files[0],files[-1])
