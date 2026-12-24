import sys
from PIL import Image, ImageDraw
d,out,w=sys.argv[1],sys.argv[2],int(sys.argv[3]); L=[int(x) for x in sys.argv[4].split(',')]; n=int(sys.argv[5]) if len(sys.argv)>5 else 6; h=w*16//9; R=-(-len(L)//n)
W=Image.new('RGB',(n*w,R*h)); D=ImageDraw.Draw(W)
for i,f in enumerate(L): W.paste(Image.open(f'{d}/{f:05d}.jpg').resize((w,h),Image.LANCZOS),((i%n)*w,(i//n)*h)); D.text(((i%n)*w+6,(i//n)*h+4),f'{f} {f/30:.2f}s',fill='yellow',stroke_width=2,stroke_fill='black')
W.save(out,quality=88)
