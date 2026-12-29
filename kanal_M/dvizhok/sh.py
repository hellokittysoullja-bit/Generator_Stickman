import sys,glob
from PIL import Image
p=sys.argv[1];L=[Image.open(f).convert('RGB') for f in sorted(glob.glob(p+'_ts_0*.png'))]
for n in range(0,(len(L)+2)//3):
    A=L[n*3:n*3+3];h=sum(a.height for a in A);o=Image.new('RGB',(1920,h));y=0
    for a in A:o.paste(a,(0,y));y+=a.height
    o.resize((1500,int(h*1500/1920))).save(f'{p}_S{n}.jpg',quality=84)
