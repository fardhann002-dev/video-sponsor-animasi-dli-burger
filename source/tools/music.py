# Original music + sound effects, synthesised from scratch. music.py 1|2 out.wav [--no-music] (effects only)
import sys, numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; which=sys.argv[1]; out=sys.argv[2]; rng=np.random.default_rng(7); NM='--no-music' in sys.argv
T={'1':860/30,'2':750/30}[which]; N=int(T*SR); L=np.zeros(N+SR*3); R=L.copy(); DK=np.ones(N+SR*3)
f=lambda m:440*2**((m-69)/12)
def flt(x,kind,fc): return sosfilt(butter(2,np.array(fc)/(SR/2),kind,output='sos'),x)
def add(x,t,g=1,pan=0,bus=None):
    if x is None: return
    i=int(t*SR); 
    if i<0 or i>=len(L): return
    x=x[:len(L)-i]*g; L[i:i+len(x)]+=x*np.sqrt((1-pan)/2)*1.414; R[i:i+len(x)]+=x*np.sqrt((1+pan)/2)*1.414
def tt(d): return np.arange(int(d*SR))/SR
def kick(g=1): t=tt(.32); return g*np.sin(2*np.pi*(48*t+26*(1-np.exp(-t*34))/1.0*.18*10/3))*np.exp(-t*11)+.25*rng.standard_normal(len(t))*np.exp(-t*400)
def clap(): 
    t=tt(.22); e=sum(np.where(t>=d,np.exp(-(t-d)*(60 if d<.02 else 22)),0) for d in(0,.009,.02)); return flt(rng.standard_normal(len(t))*e,'band',[900,5200])*.8
def hat(o=0): t=tt(.2 if o else .05); return flt(rng.standard_normal(len(t))*np.exp(-t*(20 if o else 90)),'high',7500)
def shaker(): t=tt(.09); return flt(rng.standard_normal(len(t))*np.sin(np.pi*np.minimum(t/.09,1))**2,'band',[5000,11000])
def bass(m,d): 
    t=tt(d); p=2*np.pi*f(m)*t; return np.tanh(1.8*(np.sin(p)+.28*np.sin(2*p)))*np.minimum(t*200,1)*np.exp(-t*1.8)*np.minimum((d-t)*60,1)
def pluck(m,d=1.2,br=.5):
    n=int(d*SR); P=max(2,int(SR/f(m))); b=rng.uniform(-1,1,P); b=np.convolve(b,[.25,.5,.25],'same'); y=np.empty(n)
    k=0; cur=b
    while k<n:
        e=min(P,n-k); y[k:k+e]=cur[:e]; cur=(1-br)*cur+br*np.roll(cur,1); cur*=.997; k+=P
    return y*np.exp(-tt(d)[:n]*2.2)*np.minimum((d-tt(d))*80,1)
def bell(m,d=1.1): t=tt(d); w=2*np.pi*f(m)*t; return (np.sin(w)*np.exp(-t*5)+.45*np.sin(2.756*w)*np.exp(-t*9)+.2*np.sin(5.4*w)*np.exp(-t*16))*np.minimum(t*900,1)
def marimba(m,d=.6): t=tt(d); w=2*np.pi*f(m)*t; return (np.sin(w)*np.exp(-t*8)+.35*np.sin(3.93*w)*np.exp(-t*22))*np.minimum(t*800,1)
def saw(m,d,cut):
    t=tt(d); x=sum(2*((f(m)*c*t+rng.random())%1)-1 for c in(.994,1,1.006)); return flt(x/3,'low',cut)*np.minimum(t*60,1)*np.minimum((d-t)*20,1)
def whoosh(d=.45,up=1):
    t=tt(d); n=rng.standard_normal(len(t)); e=np.sin(np.pi*(t/d)**(1.6 if up else .6))**2
    return (flt(n,'band',[500,2200])*(1-t/d)+flt(n,'band',[2000,8000])*(t/d))*e
def riser(d):
    if NM: return None
    t=tt(d); return (flt(rng.standard_normal(len(t)),'high',2500)*.5+.35*np.sin(2*np.pi*(200*t+500*t**2/d)))*(t/d)**2.4
def boom(): t=tt(1.5); return (.4 if NM else 1)*(np.sin(2*np.pi*(36*t+60*(1-np.exp(-t*14))/14))*np.exp(-t*3)+flt(rng.standard_normal(len(t))*np.exp(-t*9),'low',900)*.8)
def splash():
    t=tt(1.7); n=rng.standard_normal(len(t)); x=flt(n,'band',[700,7000])*np.exp(-t*4)*np.minimum(t*60,1)+flt(n,'low',500)*np.exp(-t*8)*1.6
    for _ in range(26): 
        s=rng.uniform(.12,1.2); k=int(s*SR); q=tt(.07); b=np.sin(2*np.pi*(rng.uniform(500,1300)*q+3500*q*q))*np.exp(-q*50)*rng.uniform(.05,.22); x[k:k+len(b)]+=b[:len(x)-k]
    return x
def pop(): t=tt(.09); return np.sin(2*np.pi*(420*t+3600*t*t))*np.exp(-t*42)
def tick(m): t=tt(.035); return np.sin(2*np.pi*f(m)*t)*np.exp(-t*110)
def shutter():
    x=np.zeros(int(.2*SR))
    for s,g in((0,1),(.075,.8)): q=tt(.03); k=int(s*SR); x[k:k+len(q)]+=flt(rng.standard_normal(len(q))*np.exp(-q*160),'band',[1800,9000])*g*1.8
    return x
def cash(t0,g=.3):
    if NM: add(bell(95,.3),t0,g*.7); add(bell(100,.8),t0+.07,g); return  # plain coin sound, not a chord
    for i,m in enumerate((84,88,91,96)): add(bell(m),t0+i*.07,g,(-.4,.4,-.2,.2)[i])
kicks=[]
def K(t,g=.95): add(kick(),t,g); kicks.append(t)
if which=='1':                      # 100 BPM, half-time, minor
    B=.6; ch=[(45,(57,60,64)),(41,(57,60,65)),(48,(55,60,64)),(43,(55,59,62))]; nb=int(T/B)+1
    for b in range(0 if NM else nb):
        t=b*B; root,tri=ch[(b//4)%4]; bar=b%4; full=t<8.3 or t>=14.4
        quiet=9.6<=t<11.9
        if b*B>=28.2: break
        if not quiet:
            if bar==0: K(t); add(bass(root-12,B*1.4),t,.42)
            if bar==1 and full: K(t+B/2,.8); add(bass(root-12,B*.8),t+B/2,.36)
            if bar==2: add(clap(),t,.6); add(bass(root-12 if full else root,B*.7),t+B/2,.3)
            if bar==3 and full: K(t+B/2,.7)
        for h in range(4):
            if not quiet or h%2==0: add(hat(),t+h*B/4,.17 if h%2==0 else .09,.25)
        if bar==3 and full:
            for h in range(3): add(hat(),t+B/2+h*B/6,.12,-.25)
        if full:
            for j,(o,m) in enumerate(((0,tri[0]+12),(.25,tri[1]+12),(.5,tri[2]+12),(.75,tri[1]+12))): add(pluck(m,.8),t+o*B,.24,(-.35,.35)[j%2])
            if bar==0:
                for m in tri: add(saw(m,B*3.9,1500),t,.05,.0)
        elif bar==0:
            for m in tri: add(saw(m,B*3.9,700),t,.07)
    for c in(1.2,2.4,4.8,8.4,9.6,14.4,16.8,19.2,24.0): add(whoosh(),c-.3,.34,rng.uniform(-.4,.4))
    for p in(.75,3.0,5.4,6.6,9.8,15.0,16.85,19.9,24.95): add(pop(),p,.4)
    for i in range(22): add(tick(84 if NM else 76+i*.9),10.3+1.5*(i/22)**1.25,.26)
    add(boom(),0,.7); add(boom(),11.8,.95); add(None if NM else bell(81),11.8,.25); add(riser(1.0),16.4,.3); add(boom(),17.4,.9); cash(17.45,.32)
    add(riser(1.6),19.9,.2); add(splash(),21.5,.75); add(boom(),21.6,.55); add(boom(),24.0,.6); cash(24.35,.18)
    for i in range(4): add(whoosh(.25),25.3+i*.25-.1,.1)
    for m in() if NM else (45,57,60,64,69): add(pluck(m,2.2),27.6,.3)
    add(boom(),27.6,.4)
else:                               # 120 BPM, bright, major
    B=.5; ch=[(48,(60,64,67,72)),(43,(59,62,67,71)),(45,(60,64,69,72)),(41,(60,65,69,72))]; nb=int(T/B)+1
    mel=[76,None,79,76,None,74,72,None, 74,None,79,74,None,71,74,None, 72,None,76,72,None,69,72,None, 69,None,72,77,None,76,74,None]
    for b in range(0 if NM else nb):
        t=b*B; root,tri=ch[(b//4)%4]
        if t>=24.0: break
        soft=16.95<t<17.4
        if not soft: K(t,.8)
        if b%2==1: add(clap(),t,.42)
        add(hat(1),t+B/2,.1,.2)
        for h in range(4): add(shaker(),t+h*B/4,.1 if h%2 else .17,-.3)
        for o,d in((0,.4),(.5,.5)) if b%2==0 else ((.5,.5),): add(bass(root-12,B*d*1.6),t+o*B,.33)
        for o in((0,.75) if b%2==0 else (.25,.5)):
            for j,m in enumerate(tri): add(pluck(m,.9,.42),t+o*B+j*.011,.15,-.25+.16*j)
        for e in range(2):
            m=mel[(b*2+e)%32]
            if m and (t<4.9 or t>=8.9): add(marimba(m),t+e*B/2,.2,.25)
    for c in(2,3.5,5,6,7,8,9,17,21): add(whoosh(.38),c-.26,.27,rng.uniform(-.4,.4))
    for p in(.95,3.55,4.0,4.5,5.05,6.05,7.05,9.5,11.5,13.5,15.5): add(pop(),p,.38)
    for s,g in((5.55,.35),(6.1,.5),(7.1,.5),(8.05,.8)): add(splash(),s,g)
    add(boom(),.95,.5); add(boom(),8.05,.6); add(boom(),9.0,.45); cash(.98,.24)
    for s in(9.0,11.0,13.0,15.0): add(shutter(),s+.12,.55)
    for s in(9.55,11.55,13.55,15.55): cash(s,.13)
    for i,s in enumerate((17.5,18,18.5,19,19.5)): add(whoosh(.22),s-.08,.18); add(pop() if NM else bell((96,91,88,84,79)[i]),s+.05,.35 if NM else .2)
    cash(17.55,.25); add(boom(),21,.5)
    for m in() if NM else (48,60,64,67,72,76): add(pluck(m,2.0,.42),24.0,.26)
    if not NM: add(bell(84),24.0,.2)
# light room + duck under kicks
ir=tt(.9); 
for ch_ in(0,1):
    x=(L,R)[ch_]; h=flt(rng.standard_normal(len(ir))*np.exp(-ir*7),'band',[300,6000]); w=fftconvolve(x,h/np.sqrt((h**2).sum()))[:len(x)]; x+=.09*w
M=np.stack([L,R],1)[:N]; fade=int(.35*SR); M[-fade:]*=np.linspace(1,0,fade)[:,None]
M=np.tanh(M*1.1)/1.1; M*=.55 if NM else .89/np.abs(M).max()
w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M*32767).astype(np.int16).tobytes()); w.close(); print(out,T,'rms',np.sqrt((M**2).mean()).round(3),'nan',np.isnan(M).any())
