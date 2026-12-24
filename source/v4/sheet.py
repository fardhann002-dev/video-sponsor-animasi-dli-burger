import sys,os
from PIL import Image, ImageDraw
d,out,w,a,b,s,n=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); L=[f for f in range(a,b,s) if os.path.exists(f'{d}/{f:05d}.jpg')]; h=w*16//9; R=-(-len(L)//n)
W=Image.new('RGB',(n*w,R*h)); D=ImageDraw.Draw(W)
for i,f in enumerate(L):
    W.paste(Image.open(f'{d}/{f:05d}.jpg').resize((w,h),Image.LANCZOS),((i%n)*w,(i//n)*h)); D.text(((i%n)*w+4,(i//n)*h+3),str(f)+('*' if f%15==0 else ''),fill='yellow',stroke_width=2,stroke_fill='black')
W.save(out,quality=86); print(W.size)
