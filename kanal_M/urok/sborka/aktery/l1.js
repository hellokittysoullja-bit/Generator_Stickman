const {K,A,list,L}=require('./l.js');const w=process.argv[2];
if(!w||w=='lica')list('01_lica',Object.keys(A.LICO2),250,270,8,(c,n)=>{A.kot(c,96,745,760,1.3,{...K.poza({lico:n})},{ten:0,og:0})});
if(!w||w=='pozy')list('02_pozy',Object.keys(A.POZY2),330,360,8,(c,n)=>{A.kot(c,165,n=='na_tsypochkah'?335:320,300,1.3,K.poza(n))});
if(!w||w=='per')list('03_truppa',Object.keys(A.PER),330,520,6,(c,n)=>{c.fillStyle='#8fa1a5';c.fillRect(0,440,330,80);A.kto(c,n,165,470,400,1.3,'stoit')},'#C9BFA6');

if(!w||w=='dela'){const N=Object.keys(A.DELA),W=[];for(const n of N)W.push(n);list('04_dela',W,330,360,8,(c,n)=>{const v=['krol','sobachkoy','bortik'].includes(n);if(v){c.fillStyle='#5FA3B5';c.fillRect(0,190,330,170)}A.delo(c,n,v?190:140,v?190:325,290,1.3)})}
if(w=='polosa'){const N=process.argv.slice(3);N.forEach(n=>{const st=.1;list('p_'+n,[...Array(16)].map((_,i)=>(i*st).toFixed(2)),320,360,8,(c,t)=>{L.TT.v=+t;const v=['krol','sobachkoy','bortik'].includes(n);if(v){c.fillStyle='#5FA3B5';c.fillRect(0,190,330,170)}A.delo(c,n,v?190:140,v?190:325,290,+t)})})}
