# tfind.py out.jpg "text" ... : best storyboard tiles for each text (one per 25 s of a video)
import sys,torch,open_clip,numpy as np,pickle,os
from pathlib import Path
from PIL import Image,ImageDraw
d="cuda" if torch.cuda.is_available() else "cpu";m,_,pre=open_clip.create_model_and_transforms("ViT-B-32",pretrained="laion2b_s34b_b79k");m.eval().to(d);tk=open_clip.get_tokenizer("ViT-B-32")
C=pickle.load(open("tl.pkl","rb")) if os.path.exists("tl.pkl") else {}
F=[f for f in sorted(Path("tl").glob("*.jpg")) if f.name not in C]
with torch.no_grad():
    for i in range(0,len(F),128):
        e=m.encode_image(torch.stack([pre(Image.open(x).convert("RGB")) for x in F[i:i+128]]).to(d));e=(e/e.norm(dim=-1,keepdim=True)).cpu().numpy()
        for f,v in zip(F[i:i+128],e):C[f.name]=v
    pickle.dump(C,open("tl.pkl","wb"));N=list(C);E=np.stack([C[n] for n in N]);q=m.encode_text(tk(sys.argv[2:]).to(d));q=(q/q.norm(dim=-1,keepdim=True)).cpu().numpy()
R=[]
for t,s in zip(sys.argv[2:],q@E.T):
    u=set();r=[]
    for i in np.argsort(-s):
        v,x=N[i][:-4].rsplit("@",1);k=(v,int(x)//25)
        if k in u:continue
        u.add(k);p=Image.open("tl/"+N[i]).convert("RGB").resize((240,135));ImageDraw.Draw(p).text((2,2),f"{v} {x}",fill="yellow",stroke_width=2,stroke_fill="black");r.append(p)
        if len(r)==16:break
    R+=[r[:8],r[8:]]
w=Image.new("RGB",(8*240,len(R)*135))
for y,r in enumerate(R):
    for x,p in enumerate(r):w.paste(p,(x*240,y*135))
w.save(sys.argv[1],quality=88);print(len(N))
