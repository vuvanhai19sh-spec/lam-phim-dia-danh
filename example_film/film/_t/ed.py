t=open('storyb.py',encoding='utf8').read()
a=t.index('VID=dict(');b=t.index('Y=lambda')
t=t[:a]+'''VID=dict(K='3JqJ1ABN6KU',P='7KjqHikTPQU',N='qVayPGWpP30',W='tDuRVZubItw',O='LN5SV_CGX7I',U='h_DrlGAIe7g',A='25rnDSsaDfo',X='MIKaXsWuofo',E='4D-DpjROiYs',D='dmHPfxhhaqs')
IN=dict(sky='K',pg7='P',nit='N',snow='W',sst='W',sup='W',slow='O',mus='U',aut_c='A',x_n2='X',x_ar='X',eve_c='E',dm='D')
ORIGIN=dict(sky=0,pg7=300,nit=580,snow=2380,sst=1226,sup=60,slow=0,mus=0,aut_c=400,x_n2=850,x_ar=612,eve_c=1150,dm=325)      # second of the whole video at which every section file starts
'''+t[b:]
t=t.replace('"""Hungarian Parliament Building, the half that lost its job (frame.md of the skill film-qc)."""','"""Charles Bridge, the lamplighter they sent home (frame.md of the skill film-qc)."""')
open('storyb.py','w',encoding='utf8').write(t)
