import sravn as s,subprocess,os,sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
K='/tmp/claude-0/s/462109446119/scratchpad/k/';R='/home/user/library_M/'
V={'M02':('v1/M02_final.mp4',[(25.6,'пять вещей, после которых не скучно'),(51.5,'четыре часа рубить одинаковые деревья'),(57.8,'игра платит сразу'),(68.6,'внимание липнет, где награда сейчас'),(128.7,'если палкой не победить'),(157.0,'два штампа на карточке: доходят чаще'),(189.9,'скучные дела режь'),(317.9,'найди в деле две минуты')],'М02: было и стало (ролик ещё не собран)'),
'M04':('v1/M04_bylo_360.mp4',[(19.0,'как прошёл этот год'),(43.4,'полка так и лежит в коробке'),(75.6,'исправлять легче, чем начинать'),(77.4,'седьмой день'),(118.0,'хватается за всё сразу'),(138.8,'новое кажется интереснее'),(172.0,'стыдно подходить к делам'),(187.5,'ругать себя не помогает')],'М04: было и стало (ролик ещё не собран)'),
'M06':('v1/M06_bylo_360.mp4',[(20.9,'совет «начинай пораньше»'),(26.0,'четыре причины'),(37.6,'три недели, успею'),(54.9,'время не чувствуется'),(118.6,'всё умножает на два'),(161.8,'срок далеко, и ничего не будет'),(228.9,'отговорка, что времени не было'),(268.9,'начал во вторник')],'М06: ещё сцены, было и стало (ролик не собран)')}
def mk(m):
    old,A,title=V[m];env=dict(os.environ,MD=R+m+'/m')
    def new(t):
        o=f'{K}z_{m}_{t}.png';subprocess.run(['node','dvizhok/render.js','full',o,str(t)],env=env,cwd=R,check=True,stdout=subprocess.DEVNULL);return Image.open(o).convert('RGB').resize((900,506))
    with ThreadPoolExecutor(2) as p:N=list(p.map(new,[a[0] for a in A]))
    O=[s.fr(old,t,f'{K}y{m}{i}.png').resize((900,506)) for i,(t,_) in enumerate(A)]
    f=s.ImageFont.truetype(s.fn,36);h=s.ImageFont.truetype(s.fn,50);rh=574
    im=Image.new('RGB',(1860,150+rh*len(A)),'#f4efe4');d=s.ImageDraw.Draw(im)
    d.text((20,12),title,font=h,fill='#111');d.text((20,92),'БЫЛО',font=f,fill='#b03a2e');d.text((940,92),'СТАЛО',font=f,fill='#2e8b57')
    for i,(t,c) in enumerate(A):
        y=150+i*rh;im.paste(O[i],(20,y));im.paste(N[i],(940,y));d.text((20,y+510),f'{int(t//60)}:{int(t%60):02d}  '+c,font=f,fill='#111')
    im.save(f'do_i_posle/{m}_sceny.jpg',quality=88);im.resize((900,int(im.height*900/1860))).save(f'{K}{m}_v.jpg')
if __name__=="__main__":
  for m in sys.argv[1:]:mk(m)
