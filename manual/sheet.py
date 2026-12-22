import sys,os
from PIL import Image
d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots')
names=sys.argv[2:];out=sys.argv[1]
ims=[Image.open(os.path.join(d,n+'.png')).convert('RGB') for n in names]
w=640
ims=[i.resize((w,int(i.height*w/i.width))) for i in ims]
cols=2;rows=(len(ims)+1)//2
hs=[max(i.height for i in ims[r*2:r*2+2]) for r in range(rows)]
S=Image.new('RGB',(w*cols+10,sum(hs)+10*rows),'white');y=0
for r in range(rows):
    for c,i in enumerate(ims[r*2:r*2+2]):S.paste(i,(c*(w+10),y))
    y+=hs[r]+10
S.save(os.path.join(d,'..',out+'.jpg'),quality=80)
