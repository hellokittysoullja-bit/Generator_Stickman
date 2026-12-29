import listy2 as L,listy3 as T,sys
for m in sys.argv[1:]:
    o,n,t,A=T.V[m];L.V[m]=(o,A,t+' (новые сцены)');L.mk(m)
