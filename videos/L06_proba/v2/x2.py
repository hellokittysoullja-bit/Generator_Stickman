# увеличение ×2 картинок второй версии (та же нейросеть, что в сборке длинных): python3 v2/x2.py komnata
import sys,os;sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba');import narezka as N
V='/home/user/Generator_Stickman/videos/L06_proba/v2/';N.G=V+'gen/';N.X=V+'x2/';os.makedirs(N.X,exist_ok=True)
for k in sys.argv[1:]:print(k,N.x2(k).shape)
