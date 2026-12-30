# ТИХО: где в готовом ролике почти ничего не двигается дольше 1,6 с. python3 dvizhok/tiho.py M17/M17_disciplina.mp4 0 714 [куда.json]
# мера: доля точек, заметно изменившихся за 0,33 с, после вычета общего сдвига камеры (фазовая корреляция)
import subprocess,numpy as np,cv2,sys,json
V=sys.argv[1];A=float(sys.argv[2]);B=float(sys.argv[3]);fps=3;W,H=480,270
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(A),'-t',str(B-A),'-i',V,'-vf',f'fps={fps},scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
pr=None;R=[]
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H:break
    a=np.frombuffer(b,np.uint8).reshape(H,W)
    if pr is not None:
        # убрать наезд/сдвиг камеры: аффинное совмещение по точкам
        pts=cv2.goodFeaturesToTrack(pr,120,.01,8);m=None
        if pts is not None and len(pts)>8:
            q,st,_=cv2.calcOpticalFlowPyrLK(pr,a,pts,None);ok=st.ravel()==1
            if ok.sum()>8:m,_=cv2.estimateAffinePartial2D(pts[ok],q[ok])
        c=cv2.warpAffine(pr,m,(W,H),borderMode=cv2.BORDER_REPLICATE) if m is not None else pr
        d=np.abs(cv2.GaussianBlur(a,(5,5),0).astype(int)-cv2.GaussianBlur(c,(5,5),0));R.append(float((d[8:-8,8:-8]>22).mean()*100))
    pr=a

if len(sys.argv)>4:json.dump(R,open(sys.argv[4],'w'))
R=np.array(R);k=0;n=len(R)
while k<n:
    if R[k]<.55:
        j=k
        while j<n and R[j]<.55:j+=1
        if (j-k)/fps>=1.6:print(f'{A+k/fps:.1f}–{A+j/fps:.1f} с ({(j-k)/fps:.1f} с), движение {R[k:j].mean():.2f} %')
        k=j
    else:k+=1
