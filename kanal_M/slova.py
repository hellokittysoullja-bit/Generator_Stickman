import json,sys
W=json.load(open(f'/home/user/library_M/{sys.argv[1]}/m/words.json'));a0=float(sys.argv[2]) if len(sys.argv)>2 else 0;b0=float(sys.argv[3]) if len(sys.argv)>3 else 1e9;o='';n=0
for i,(w,a,b) in enumerate(W):
    if a<a0 or a>b0:continue
    g=a-(W[i-1][2] if i else 0)
    if n%4==0 or g>.3:o+=('\n' if g>.35 else '')+f' [{a:.1f}]';n=0
    n+=1;o+=' '+w
print(o)
