# отрисовать все новые звуки и фоны в wav: python3 sint.py zv [имя…]
import sys,time;sys.path.insert(0,'/home/user/library_M/dvizhok');import audio2 as a
V='voda voda:kran voda:kapli plesk plesk:mal plesk:bomb odeyalo odeyalo:sbros bumaga bumaga:myat bumaga:list rvet rvet:tkan skrip skrip:pol dver dver:zakr dver:hlop dver:stuk dverca dverca:zakr dverca:shkaf holod holod:start holod:stop poezd:4 poezd:gudok poezd:tormoz uda uda:mal uda:zhelezo uda:glu svist svist:niz svist:tonko shagi:n=5 shagi:plitka:n=5 shagi:kover:n=5 shagi:asfalt:n=5 shagi:sneg:n=5 shagi:trava:n=5 shagi:voda:n=5 shagi:bosikom:n=5 vzdoh vzdoh:vyd vzdoh:ah otzhim otzhim:ustal zub_shchetka dush dush:vkl chaynik chaynik:svist chaynik:klik golubi:3 golubi:vzlet myau myau:vopros myau:krik myau:dovol myau:murr myau:ship klyuchi klyuchi:pol klyuchi:zamok klyuchi:ishchet lampochka lampochka:perg lampochka:pat pechat pechat:klava serdce:4 serdce:bystro:3 tikane:4 tikane:budil molniya vibro kassa foto hrap shina velo velo:tresh shkvor kniga kniga:zahl zvonok zvonok:lift galka budilnik lozhka grohot korzina hrust tr_voda tr_odeyalo tr_rvet tr_dver tr_poezd tr_klyaksa tr_lastik tr_temno tr_shtorka tr_bumaga'.split()
if __name__=='__main__':
    o=sys.argv[1];w=sys.argv[2:]
    for k in V:
        if w and k.split(':')[0] not in w:continue
        t0=time.time();x=a.zvuk(k,0,.12,.12);a.wav(f"{o}/{k.replace(':','-')}.wav",x[0]*1.6);print(k,round(len(x[0])/a.SR,2),'сек, счёт',round(time.time()-t0,2),'слух',round(x[3],1),'пик',round(float(abs(x[0]).max())*1.6,2))
    for k in a.MESTA:
        if w and 'fon' not in w and 'fon-'+k not in w:continue
        t0=time.time();x=a.fon(k,14);a.wav(f'{o}/fon-{k}.wav',x*.1/a.np.sqrt(a.np.mean(a.kw(x)**2)));print('ФОН',k,round(time.time()-t0,1))
