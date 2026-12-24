# comp.py 1|2 f0 f1 out.mp4 : footage + grade + camera move + shading + overlay
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, subprocess, numpy as np, cv2
cv2.setNumThreads(1)
S=ROOT+'/vid'; W,H=1080,1920
v,f0,f1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
# start s, clip, offset s, speed, shade (b=bottom t=top n=navy blur m=navy photo-bg), focus y
SEG={'1':[(0,'a1',.1,1,'b',.35),(1.2,'a2',.1,1,'b',.35),(2.4,'b',0,1,'b',.5),(4.8,'c',.1,1,'b',.5),(8.4,'d',.1,1,'b',.45),(9.6,'e',.2,1,'b',.35),(14.4,'f1',.1,1,'b',.35),(16.8,'f2',.1,1,'b',.4),(19.2,'g',.2,1,'t',.6),(24.0,'h',1.35,.6,'n',.5)],
     '2':[(0,'p1',.1,1,'b',.35),(2,'p2',1.2,1,'b',.4),(3.5,'p3',.3,1,'b',.5),(5,'p4',.2,1,'b',.5),(6,'p5',.2,1,'b',.45),(7,'p6',.2,1,'b',.45),(8,'p7',.1,1,'b',.45),(9,'p3',.1,.5,'m',.5),(17,'p2',.1,.8,'m',.5),(21,'p3',.2,1,'n',.5)]}[v]
END={'1':860,'2':750}[v]; IMPACT={'1':[0,11.8,17.4,21.6,24.0],'2':[.95,8.05]}[v]
navy=np.array([69,37,11],np.float32)
yy=np.linspace(0,1,H)[:,None,None]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
top=.42*(1-sm(.02,.17,yy)); SH={'b':np.maximum(top,(.44 if v=='1' else .52)*sm(.46,.74,yy)),'t':np.maximum(.55*(1-sm(.16,.36,yy)),0*yy),'n':.52+.16*(1-sm(0,.5,yy)),'m':.62+0*yy}
SH={k:np.ascontiguousarray(np.broadcast_to(x,(H,W,1)).astype(np.float32)) for k,x in SH.items()}
x=np.arange(256)/255.
def curve(c,g,lift): y=x**g; y=y+c*(y-.5)*(1-np.abs(2*y-1)); return np.clip(lift+(1-lift)*y,0,1)
def lut(b,g,r): return np.stack([np.clip(q*255,0,255) for q in(b,g,r)],1).astype(np.uint8)[None]
LUT=lut(curve(.16,.84,.012),curve(.16,.81,.01),curve(.16,.79,.01)) if v=='1' else lut(curve(.16,1.06,.035)*.95,curve(.18,.97,.02),curve(.2,.92,.025))
SAT=1.08 if v=='1' else 1.05
def grade(im):
    im=cv2.LUT(im,LUT); g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.addWeighted(im,SAT,g,1-SAT,0)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','10','-threads','2',out],stdin=subprocess.PIPE)
for i,(st,clip,off,sp,sh,fy) in enumerate(SEG):
    a=round(st*30); b=round(SEG[i+1][0]*30) if i+1<len(SEG) else END
    if b<=f0 or a>=f1: continue
    cap=cv2.VideoCapture(f'{S}/clips/{clip}.mov'); idx=-1; cur=prev=None
    for f in range(max(a,f0),min(b,f1)):
        pos=off*30+(f-a)*sp; k=int(pos); fr=pos-k
        while idx<k+1:
            ok,im=cap.read()
            if not ok: print('short',clip,f); prev=cur; idx+=1; continue
            prev,cur=cur,im; idx+=1
        base=prev if fr<.02 else cv2.addWeighted(prev,1-fr,cur,fr,0)
        t=f/30; u=(f-a)/30; z=1.0+.05*(u/((b-a)/30))+(.10*np.exp(-u*11) if a else 0); dx=dy=0
        for q in IMPACT:
            if 0<=t-q<.4: e=np.exp(-(t-q)*12); z+=.05*e; dx+=16*e*np.sin((t-q)*95); dy+=12*e*np.cos((t-q)*80)
        z=max(z,1.0+2*max(abs(dx)/W,abs(dy)/H/fy if fy else 0))
        cx,cy=W/2,H*fy; M=np.float32([[z,0,cx-z*cx+dx],[0,z,cy-z*cy+dy]])
        if sh in 'nm':
            s=cv2.resize(cv2.warpAffine(base,M,(W,H),borderMode=cv2.BORDER_REFLECT),(270,480),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),7 if sh=='m' else 2.2); im=cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC)
            g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)[...,None]/255; im=np.minimum(g*np.array([200,140,92],np.float32)*.75+im*.25,255)
        else: im=grade(cv2.warpAffine(base,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)).astype(np.float32)
        im=im*(1-SH[sh])+navy*SH[sh]
        if a and f-a<2: im=im+(255-im)*(.34,.14)[f-a]
        ov=cv2.imread(f'{S}/ov/r{v}/{f:05d}.png',cv2.IMREAD_UNCHANGED); al=ov[...,3:].astype(np.float32)/255
        im=im*(1-al)+ov[...,:3].astype(np.float32)*al
        p.stdin.write(np.clip(im+.5,0,255).astype(np.uint8).tobytes())
p.stdin.close(); print(out,p.wait())
