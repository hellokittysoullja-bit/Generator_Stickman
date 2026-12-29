const{list,lin,I}=require('./pol.js');const P=Object.keys(I.POH);const A=(im,t,S,o={})=>({im,t,f:(c,T)=>I.akt(c,T,S,{x:270,y:1010,h:760,...o})});
const w=(k)=>{const S=[[.2,'idet',1500,{kak:k}]];return A(k,lin(.2,1.9*I.POH[k].per+.3,10),S,{})};
if(process.argv[2]=='p')list('h_pohodki',P.map(w),{w:900,h:900,m:.262});
if(process.argv[2]=='p2')list('h_pohodki2',P.map(k=>({im:k,t:lin(1.2,1.2+I.POH[k].per,10),f:(c,T)=>{const S=[[0,'idet',3000,{kak:k}]],s=I.spektakl(T,S,{x:270});c.translate(270-s.x,0);for(let i=0;i<20;i++){c.fillStyle='#8a7f68';c.fillRect(i*200,1012,8,60)}I.nesi(c,T,s)}})),{w:560,h:900,m:.42});
if(process.argv[2]=='d')list('h_dvizh',[
 A('разворот',lin(.35,.95,10),[[.4,'разворот']]),
 A('садится',lin(.35,1.4,10),[[.4,'садится']],{x:330}),
 A('встаёт',lin(.3,1.3,10),[[.4,'встаёт']],{x:250,nachalo:'sidit_rovno'}),
 {im:'ложится',t:lin(.3,1.8,10),f:(c,T)=>{c.scale(.62,.62);c.translate(180,480);I.akt(c,T,[[.4,'ложится']],{x:420,nachalo:'sidit_rovno'})}},
 A('садится на пол',lin(.3,1.9,10),[[.4,'upal_na_popu']],{x:270}),
 A('толкнули',lin(.35,2.2,10),[[.4,'tolknuli']],{x:380}),
 A('споткнулся',lin(.3,2.3,10),[[.4,'spotknulsya']],{x:170}),
 ],{});
if(process.argv[2]=='y')list('h_yuz',[A('торопится + юз',lin(.2,3.6,10),[[.2,'идёт торопится к 900',{yuz:1}]],{x:0}),A('споткнулся на ходу',lin(1.3,3.8,10),[[.2,'идёт бодро к 700'],[2,'споткнулся']],{x:0}),A('пошёл обратно',lin(.2,3.6,10),[[.2,'идёт к 500'],[1.8,'передумал на полпути'],[3,'идёт устало к 100']],{x:200})],{w:1300,h:900,m:.18,x0:-100});
