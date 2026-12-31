# colour contact sheet straight from the sources: list, out, cols
import sys,cv2,numpy as np
R=[]
for x in open(sys.argv[1]):
    a=x.strip().split('|')
    if len(a)<3:continue
    f=f'../02_FOOTAGE/{a[1]}.mp4' if a[1].startswith('yt/') else f'../02_FOOTAGE/px/{a[1]}.mp4'
    v=cv2.VideoCapture(f);v.set(0,(float(a[2])+2.4*float((a[3:4] or ['1'])[0] or 1))*1000);ok,im=v.read()
    if not ok:im=np.zeros((9,16,3),np.uint8)
    c=eval(a[4]) if len(a)>4 and a[4] else [0,0,1];h,w=im.shape[:2];W=int(w*c[2]);H=min(h,W*9//16);X=int(w*c[0]);Y=min(int(h*c[1]),h-H);im=cv2.resize(im[Y:Y+H,X:X+W],(480,270));cv2.putText(im,a[0]+' '+a[1][-9:]+'@'+a[2],(4,18),0,.55,(0,0,0),3);cv2.putText(im,a[0]+' '+a[1][-9:]+'@'+a[2],(4,18),0,.55,(0,255,255),1);R.append(im)
c=int(sys.argv[3])
while len(R)%c:R.append(np.zeros_like(R[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]))
