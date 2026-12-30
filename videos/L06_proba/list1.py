from PIL import Image
o=Image.new('RGBA',(1900,1060),'#cfe3f4');x=10;C='sloi/'
for n,s in (('telefon',.9),('pol_l',.8),('pol_s',.8),('pol_r',.8),('karandash',1),('ogon_n',.6),('ogon_z',.6),('ogon_g',.6)):
    a=Image.open(C+n+'.png').convert('RGBA');a=a.resize((int(a.width*s),int(a.height*s)),3);o.alpha_composite(a,(min(x,1900-a.width),10));x+=a.width+(0 if n in('pol_l','pol_s') else 14)
a=Image.open(C+'taburet.png');o.alpha_composite(a.resize((460,314)),(1000,740));b=Image.open(C+'stol_sv_ch.png').convert('RGBA').crop((0,900,1100,1850)).resize((520,449));o.alpha_composite(b,(1370,610));o.save('/tmp/claude-0/s/462109446119/scratchpad/q.png')
