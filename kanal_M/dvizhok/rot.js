// РОТ ПО ГРОМКОСТИ: golos.wav -> 0..1 на кадр. Огибающая 33 мс, порог по 95-му проценту, закрытие на п/б/м, форма по гласной
const fs=require('fs');
module.exports=(wav,wordsF,fps=30)=>{const b=fs.readFileSync(wav);let o=12,sr=48000,ch=1,bits=16,d0=44,len=0;while(o<b.length-8){const id=b.toString('ascii',o,o+4),n=b.readUInt32LE(o+4);if(id=='fmt '){ch=b.readUInt16LE(o+10);sr=b.readUInt32LE(o+12);bits=b.readUInt16LE(o+22)}if(id=='data'){d0=o+8;len=Math.min(n,b.length-d0);break}o+=8+n+(n&1)}
 if(bits!=16)throw Error('жду 16 бит, пришло '+bits);const N=len/2/ch|0,h=sr/fps,F=Math.floor(N/h),E=new Float32Array(F);
 for(let f=0;f<F;f++){let s=0,k=0;for(let i=Math.floor(f*h);i<(f+1)*h;i+=2){const v=b.readInt16LE(d0+i*2*ch)/32768;s+=v*v;k++}E[f]=Math.sqrt(s/k)}
 const top=[...E].sort((a,b)=>a-b)[Math.floor(F*.95)],W=JSON.parse(fs.readFileSync(wordsF)),A=new Float32Array(F),V=new Array(F).fill('');
 for(let f=0;f<F;f++)A[f]=Math.pow(Math.max(0,Math.min(1,(E[f]/top-.08)/.8)),.7);
 for(const[w,a,z]of W){const L=[...w.toLowerCase()].filter(x=>/[а-яё]/.test(x));L.forEach((l,i)=>{const t=a+(z-a)*(i+.5)/L.length,f=Math.round(t*fps);if(f>=F)return;if('пбм'.includes(l))A[f]*=.1;if('уюо'.includes(l))V[f]='o';else if('иеэы'.includes(l))V[f]='e';else if('аяё'.includes(l))V[f]='a'})}
 for(let f=1;f<F;f++)V[f]=V[f]||V[f-1];
 // форма держится не меньше 2 кадров: рот меняется «на двойках», как в рисованной
 const T=new Float32Array(F);for(let f=0;f<F;f++)T[f]=A[f-f%2];return{T,V,F,E,top}};
