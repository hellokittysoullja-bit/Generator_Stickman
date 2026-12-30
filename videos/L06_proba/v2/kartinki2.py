# Картинки второй версии пробы: образцы стиля — только рисунки владельца (комната и мебель), плюс план расстановки. python3 kartinki2.py имя
import sys,os,json,base64,io
R='/home/user/Generator_Stickman';sys.path.insert(0,R+'/scripts');os.chdir(R)
import env;env.load_env()
import llm_gateway as G, frame_generator as F
from PIL import Image
P=R+'/videos/L06_proba/v2/';D=P+'gen/';MODEL='cx/gpt-image-2.5';B='library/cat/originals/'
url=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
KOMNATA=B+'2026-12-10_owner_kot_noutbuk_stol_okno_3c3b4781.png';STOL=B+'2026-12-10_owner_kot_noutbuk_telefon_3b886d30.png';KRESLO=B+'2026-12-26_owner_kot_kreslo_den_rozhdeniya_belyi_fon_a556a019.png';SHVABRA=B+'2026-12-10_owner_kot_shvabra_uborka_eab12b05.png';KOVRIK=B+'2026-12-10_owner_kot_mysh_kovrik_c2e93a5b.png'
marks=open('look/hero_marks.txt').read().strip().rstrip('.')
PHONE=F.PHONE_REF
BEZ_OGNYA='The tip of its curled tail is plain black fluffy fur: in this picture there is no flame, no fire, no sparks, no smoke and no glow on the tail (the flame is added later by the editor)'
RUKA=('Draw everything with exactly the same hand as these reference pictures, so that the new picture could hang next to them as one more page of the same book: the same dark ink pen line of one even medium weight, a little rough where it meets the paper grain, '
 'the same light watercolour washes with visible fine paper grain and small darker pools of paint at the edges, the same soft pale grey shadow behind and under every thing, the same pure white walls with a lot of air. '
 'Wood is always pale sandy beige, light and slightly greyish, never orange, never yellow, never dark brown. Cloth is dusty: dusty pink, dusty blue, sage green. Leaves are fresh green. Every thing stands or hangs in its natural place in the room, casts its soft shadow and belongs to the same room')
Z={
'komnata':dict(refs=[(KOMNATA,'is the main character\'s room: this very room has to be drawn again, with the same shelf with the hanging green plant in a light-grey pot and the grey cat-shaped pot, the same two pictures taped to the wall, the same window with the sky and the green bushes, the same table wood, the same grey laptop, the same books'),
  (STOL,'is drawn by the same hand: take from it the table seen from the front with its thick pale legs, the wooden seat with the flat dusty-pink cushion and the thin line weight'),
  (KRESLO,'is drawn by the same hand: take from it how much white wall and air there is, how the floor and the soft shadow under furniture are drawn'),
  ('PLAN','is only a rough layout plan in thin grey lines: put every thing at the place and in the size it has there, but draw it properly in the style of the first three references; the thin grey lines themselves are not in the picture')],
 kadr=('The same room by daylight, seen straight from the front from a few steps away, with nobody in it. Across the picture stands the wide wooden work table, seen from the front, two thick legs at the left and at the right end. Exactly in the middle of the table stands the open grey laptop turned to the viewer: '
  'its big screen is one plain pure white rectangle seen straight from the front, below it a narrow strip of the grey keyboard. At the left end of the table lie two closed books, a dusty-blue one on a sand-coloured one, beside them one blank sheet of paper. Right of the laptop stands one dusty-blue mug. '
  'In front of the table, a little left of the middle, stands one low wooden stool with a flat dusty-pink cushion; between the cushion and the table edge there is white wall. On the wall at the left hangs the shelf with the hanging plant and the cat-shaped pot, next to it the two taped pictures: a green landscape and a grey paw print. '
  'On the wall at the right is the big window with two panes, one above the other, a pale wooden frame and a window sill: behind the clean glass a light-blue sky with white clouds and green round bushes below. Behind the table legs runs one thin floor line, the floor below it is white with a very soft pale beige-grey wash and soft shadows under the table and the stool')),
'shkaf':dict(kot=1,plan='plan_shkaf.png',refs=[(SHVABRA,'is drawn by the hand this film is drawn by: take from it the pale sandy wood of the cabinet with small round dark-grey door knobs, the ink line, the fur and the amount of white'),
  (KOVRIK,'is drawn by the same hand: take from it the wooden shelf, the dusty-blue cloth, how close things in a room are drawn'),
  ('look/hero.png','is the main character: keep exactly its head, face, colors, markings and body proportions; change only pose, action and expression'),
  ('look/phone.png',PHONE),
  ('PLAN','is only a rough layout plan in thin grey lines: put every thing at the place and in the size it has there, but draw it properly in the style of references 1 and 2; the thin grey lines themselves are not in the picture')],
 kadr=('A wide low wardrobe of pale sandy wood stands at a white wall, seen straight from the front, both doors are wide open to the sides, each door with one small round dark-grey knob; it fills almost the whole picture. Behind it runs one thin floor line, the floor is white with a very soft pale wash and a soft shadow. '
  'Inside the wardrobe there is only a light soft grey-beige shade, so that every thing in it is clearly visible, the back wall is made of pale boards. On the upper shelf stand a straw basket and a folded dusty-blue blanket. Under the shelf on wooden hangers hang a dusty-blue jacket and a sage-green scarf at the left and a cream-coloured sweater at the right. '
  'On the bottom of the wardrobe between the clothes sits the main character, front view, big, with a dusty-pink towel around its shoulders like a warm cape; its whole head with both ears is uncovered. It holds the phone upright in both front paws in front of its chest: the back of the phone with the square three-lens camera block is turned to the viewer, the screen, turned to the character, lights its chin and cheeks from below with soft pale light. '
  'It has just been caught red-handed: it looks straight at the viewer, the eyes are wide open and round, the brows are up, the mouth is one tiny straight line. Its curled tail comes out from under the towel at the right side of the body and rises, the tip high in the air in front of the plain back wall with empty space all around the tip')),
}
def prompt(z):
    p=[];refs=[]
    for i,(f,t) in enumerate(z['refs'],1):refs.append(P+z.get('plan','plan.png') if f=='PLAN' else f);p.append(f'Reference image {i} {t}')
    p.append(RUKA);p.append('SCENE: '+z['kadr'])
    if z.get('kot'):p+=[marks,BEZ_OGNYA]
    p+=['Every surface is clean and unmarked: a blank white screen, blank paper, plain book covers','The picture is composed for a wide 16:9 film frame']
    return '. '.join(x.rstrip('. ') for x in p)+'.',refs
def bal():return G.Gateway()._request('GET','/balance',timeout=20)['balance']
if __name__=='__main__':
    k=sys.argv[1];z=Z[k];p,refs=prompt(z)
    if len(sys.argv)>2:print(p,refs);sys.exit()
    b=bal();g=G.Gateway(spend_cap=240000);im,c=g.image(MODEL,p,z.get('razmer','2048x1152'),'medium',images=[url(r) for r in refs],timeout=600)
    n=D+k+'.png';q=1
    while os.path.exists(n):q+=1;n=D+f'{k}_{q}.png'
    open(n,'wb').write(im[0]);json.dump({'prompt':p,'refs':refs,'price':c},open(n[:-4]+'.json','w'),ensure_ascii=False,indent=1);b2=bal();print(n,Image.open(io.BytesIO(im[0])).size,'цена',c,'списано',b-b2,'осталось',b2)
