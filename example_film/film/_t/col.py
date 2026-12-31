import json
m=dict(mix=1.)
D={'au6':dict(wb=[1.02,.985,1.02]),'au':dict(gamma=1.6),'41549697':dict(gamma=.7,**m),'pgl':dict(gamma=.65,**m),'a0':dict(wb=[1.,.985,1.02],sat=.86),'34914812':dict(wb=[.93,.995,1.1],sat=.85),'lx':dict(wb=[1.,.985,1.03]),'la4':dict(gamma=2.1),'pb83421':dict(roof=72.,wb=[.975,1.005,.995]),'41326793':dict(gamma=1.7,**m),
 'pgf':dict(wb=[.92,1.,1.13],sat=.72,**m),'sst':dict(wb=[1.05,.98,.92],**m),'su1':dict(wb=[1.04,.97,1.],**m),'pgb':dict(gamma=.82,**m),'17550934':dict(wb=[1.05,.95,1.06]),
 'ni4':dict(wb=[1.05,1.,.92]),'n11':dict(wb=[1.07,1.,.87]),'ni5':dict(wb=[1.05,1.,.92]),'sn3':dict(wb=[1.04,.98,.98])}
json.dump(D,open("colour.json","w"),indent=1)
