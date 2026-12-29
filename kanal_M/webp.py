import glob,os,sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
v=sys.argv[1]
def f(p):Image.open(p).convert('RGB').save(f'/home/user/library_M/otdat/{os.path.basename(p)[:-4]}.webp',quality=96,method=4)
F=sorted(glob.glob(f'/home/user/library_M/originals/{v}_*.png'));list(ThreadPoolExecutor(2).map(f,F));print(len(F));print(' '.join(os.path.basename(p)[:-4] for p in F))
C=5;G=Image.new('RGB',(C*384,((len(F)+C-1)//C)*262),'white')
for i,p in enumerate(F):im=Image.open(p).convert('RGB');im.thumbnail((380,258));G.paste(im,(i%C*384,i//C*262))
G.save(f'/tmp/claude-0/s/462109446119/scratchpad/{v}_list.jpg',quality=85)
