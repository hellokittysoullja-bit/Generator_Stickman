const {list,V,K,q,G,Lp}=require('./l0.js');
const L=(n,p,o,x=100,y=640)=>Lp(n,p,o,1.6,x,y);
list('6_lapa',[L('limon','neset',{dy:60}),L('cheburek','neset',{dy:40,dx:-20,o:{v:.34}}),L('fonarik','ukaz',{po:1,dy:30,dx:0,o:{l:260}},40),L('shchetka','neset',{dy:60}),L('svistok','neset',{dy:30}),L('zapiska','neset',{dy:40}),L('zapiska','neset',{dy:40,o:{n:2}}),L('detektiv','neset',{dy:60}),
L('kasha','neset',{dy:14,dx:-30}),L('abon','ukaz',{dy:40}),L('klBras','ukaz',{dy:120}),L('tortKus','neset',{dy:8,dx:-40}),L('biletT','ukaz',{dy:40}),L('propusk','ukaz',{dy:250}),L('dnevB','neset',{dy:30,dx:-60,o:{zakr:1}}),L('kistZ','neset',{dy:130}),
L('sumkaS','stoit',{dy:260,k:.9},150,480),L('sumkaD','stoit',{dy:236,k:.85},150,480),L('oblozhka','chitaet',{dy:60}),L('podstak','neset',{dy:40}),L('osheynik','ukaz',{dy:80}),L('roman','neset',{dy:50,k:.8}),L('korm','neset',{dy:60,k:.8}),L('kasseta','neset',{dy:50})],{w:480,h:440,n:6,z:.75});
