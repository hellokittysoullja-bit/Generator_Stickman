# Библиотека вырезок М: режет все листы sh_/ob_ из originals в biblioteka/cut (3 дрожащих варианта + моргание), пишет index.json
import sys,os,glob,json,cv2
B='/home/user/library_M/biblioteka/';O='/home/user/library_M/originals/'
src=open('/home/user/library_M/M07/m/prep.py').read().split('for n in sys.argv[1:]:')[0].replace("HERE=os.path.dirname(os.path.abspath(__file__))+'/'","HERE='"+B+"'")
exec(src)
O='/home/user/library_M/originals/'
def one(p):
    n=os.path.basename(p)[:-4];v,k,r=n.split('_',2);im=cv2.imread(p);ch=k=='sh';out={}
    if ch and r!='lica':im=chin2(im)
    for j,c in enumerate(cut(im,*((2,2) if ch else (3,2)),ch)):
        if c is None:continue
        if r=='lica':c=chin(c)
        nm=f'{v}_{r}{j}';E,F=save(c,'cut/'+nm,1.0,ch);out[nm]=dict(h=c.shape[0],w=c.shape[1],sheet=n,blink=E>0,kind='pose' if ch else 'object')
    return out
if __name__=='__main__':
    from multiprocessing import Pool
    F=[f for f in sorted(glob.glob(O+'m0[2-9]_sh_*.png')+glob.glob(O+'m0[2-9]_ob_*.png'))]
    with Pool(4) as P:R=P.map(one,F)
    D={};[D.update(r) for r in R];json.dump(D,open(B+'index.json','w'),ensure_ascii=False,indent=0);print(len(F),'листов',len(D),'вырезок')
