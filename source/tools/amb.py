import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,subprocess,numpy as np,wave
S=ROOT+'/vid'; SR=48000; v=sys.argv[1]
SEG={'1':[(0,'a1',.1,1.2,.16),(1.2,'a2',.1,1.2,.16),(2.4,'b',0,2.4,.3),(4.8,'c',.1,3.6,.2),(8.4,'d',.1,1.2,.16),(9.6,'e',.2,4.8,.2),(14.4,'f1',.1,2.4,.12),(16.8,'f2',.1,2.4,.1),(19.2,'g',.2,4.8,.45)],
     '2':[(0,'p1',.1,2,.16),(5,'p4',.2,1,.3),(6,'p5',.2,1,.35),(7,'p6',.2,1,.35),(8,'p7',.1,1,.35)]}[v]
w=wave.open(f'{S}/m{v}.wav'); m=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)/32768.
m=m*.92
for st,c,off,d,g in SEG:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(off),'-t',str(d),'-i',f'{S}/clips/{c}.mov','-vn','-f','s16le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.int16).reshape(-1,2)/32768.
    r=np.sqrt((a**2).mean())+1e-4; a=a*min(g/r*.28,3); n=int(.03*SR); e=np.ones(len(a)); e[:n]=np.linspace(0,1,n); e[-n:]=np.linspace(1,0,n); i=int(st*SR); a=(a*e[:,None])[:len(m)-i]; m[i:i+len(a)]+=a
m=np.tanh(m); o=wave.open(f'{S}/mix{v}.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((m*32700).astype(np.int16).tobytes()); o.close()
