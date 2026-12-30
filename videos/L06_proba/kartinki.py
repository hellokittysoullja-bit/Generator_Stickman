# Картинки пробы L06: листы поз и планы сцен в стиле картинок владельца (образцы look/style, герой, телефон). python3 kartinki.py имя [имя…]
import sys,os,json,base64,io,threading
R='/home/user/Generator_Stickman';sys.path.insert(0,R+'/scripts');os.chdir(R)
import env;env.load_env()
import llm_gateway as G, frame_generator as F
from PIL import Image
D=R+'/videos/L06_proba/gen/';MODEL='cx/gpt-image-2.5'
url=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
marks=open('look/hero_marks.txt').read().strip().rstrip('.')
pal=open('look/palette.txt').read().strip()
a='; the orange tail flame is small, never taller than its ear';assert a in pal,'палитра изменилась'
pal_hero=pal.replace(a,'').rstrip('. ')
BEZ_OGNYA='The tip of its curled tail is plain black fluffy fur: in this picture there is no flame, no fire, no sparks, no smoke and no glow on the tail (the flame is added later by the editor)'
ENOT=('a raccoon: the main character\'s friend from the same storybook, about the same height, chubby and round, soft warm grey-brown fur drawn with fine short ink strokes, a dark charcoal mask around the eyes, '
 'white eyebrow patches and a white muzzle, a small black nose, small round ears with white edges, small round amber eyes with one white highlight each, a thick tail with dark rings, dark paws; '
 'a plain round silver stopwatch hangs on a red cord around its neck; no clothes')
LIST=('Two separate finished drawings on one sheet of pure clean white paper, side by side, one in the left half and one in the right half, with a wide empty white gap between them; each drawing is complete, as big as its half allows, '
 'and does not touch the edges of the sheet or the other drawing. No dividing line, no frame, no ground, no shadow under them')
Z=json.load(open(R+'/videos/L06_proba/zadaniya.json'))
def prompt(z):
    p=['Reference images 1-3 show only the drawing style: take from them the line work, shading and simplicity, never their content, characters or colour scheme (the colours come from the palette below)'];n=3;refs=['look/style/1_komnata.png','look/style/2_boks.png','look/style/3_chelovek.png']
    if z.get('kot'):
        n+=1;refs.append('look/hero.png');p+=[f'Reference image {n} is the main character: keep exactly its head, face, colors, markings and body proportions; change only pose, action and expression',marks,BEZ_OGNYA]
    if z.get('tel'):n+=1;refs.append('look/phone.png');p.append(f'Reference image {n} {F.PHONE_REF}')
    for f,t in z.get('ref',[]):n+=1;refs.append('videos/L06_proba/gen/'+f+'.png');p.append(f'Reference image {n} {t}')
    s=z['kadr'].replace('{ENOT}',ENOT)
    if z.get('list'):p.append(LIST)
    p.append('SCENE: '+s)
    p.append(pal_hero if z.get('kot') else F.palette_without_hero(pal))
    p+=[F.CLEAN_SURFACES,'Keep everything well inside the picture, away from the edges' if not z.get('kray') else 'The picture is composed for a wide 16:9 film frame','Draw everything in exactly the drawing style of the style references']
    return '. '.join(x.rstrip('. ') for x in p)+'.',refs
def bal():return G.Gateway()._request('GET','/balance',timeout=20)['balance']
def one(k):
    z=Z[k];p,refs=prompt(z);g=G.Gateway(spend_cap=240000)
    try:im,c=g.image(MODEL,p,z.get('razmer','2048x1152'),z.get('kach','medium'),images=[url(r) for r in refs],timeout=600)
    except Exception as e:print(k,'ОШИБКА',str(e)[:300]);return
    open(D+k+'.png','wb').write(im[0]);json.dump({'prompt':p,'refs':refs,'price':c},open(D+k+'.json','w'),ensure_ascii=False,indent=1);print(k,Image.open(io.BytesIO(im[0])).size,c,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='--tekst':
        for k in sys.argv[2:]:print(k,prompt(Z[k])[0],'\n')
        sys.exit()
    b=bal();T=[threading.Thread(target=one,args=(k,)) for k in sys.argv[1:]];[t.start() for t in T];[t.join() for t in T];b2=bal();print('списано',b-b2,'осталось',b2)
