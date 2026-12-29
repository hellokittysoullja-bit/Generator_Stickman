import json,base64,glob,os,sys
v=sys.argv[1];d={os.path.basename(p):base64.b64encode(open(p,'rb').read()).decode() for p in sorted(glob.glob(f'otdat/{v}_*.webp'))}
json.dump(d,open(f'otdat/{v.upper()}_pics.json','w'));print(len(d),os.path.getsize(f'otdat/{v.upper()}_pics.json'))
