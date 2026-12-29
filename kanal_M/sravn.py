import subprocess,sys
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
F='/home/user/Generator_Stickman/'
import glob
fn=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans-Bold.ttf' in f or 'LiberationSans-Bold.ttf' in f][0]
def fr(v,t,o):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',v,'-frames:v','1','-vf','scale=900:-1',o],check=True);return Image.open(o).convert('RGB')
def sheet(old,new,A,out,title):
    f=ImageFont.truetype(fn,38);h=ImageFont.truetype(fn,54)
    jobs=[(v,t,f'/tmp/claude-0/s/462109446119/scratchpad/k/_{i}_{j}.png') for i,(t,s) in enumerate(A) for j,v in enumerate((old,new))]
    with ThreadPoolExecutor(4) as p: I=list(p.map(lambda a:fr(*a),jobs))
    rh=506+66;W=1860;im=Image.new('RGB',(W,150+rh*len(A)+10),'#f4efe4');d=ImageDraw.Draw(im)
    d.text((20,12),title,font=h,fill='#111');d.text((20,92),'БЫЛО',font=f,fill='#b03a2e');d.text((950,92),'СТАЛО',font=f,fill='#2e8b57')
    for i,(t,s) in enumerate(A):
        y=150+i*rh;im.paste(I[2*i],(20,y));im.paste(I[2*i+1],(940,y))
        m=f'{int(t//60)}:{int(t%60):02d}  '
        d.text((20,y+510),m+s,font=f,fill='#111')
    im.save(out,quality=88)
if __name__=='__main__':
    import json;a=json.load(open(sys.argv[1]));sheet(*a)
