"""Hold a hand-held clip on a smooth path: python poly.py <in> <out> <from s> <to s> <degree> <points may lie apart, pixels> [swing kept, 0-1] [level]
The camera path (shift, turn, size) is replaced by a low polynomial; prints how much of the picture the correction costs.
level: takes back the jumps of a phone that changes its brightness by itself (measured on the same points of the wall)."""
import sys,subprocess,cv2,numpy as np
src,out,a,b,deg=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]);c=cv2.VideoCapture(src);fps=c.get(5);c.set(0,a*1000);F=[]
while len(F)<int((b-a)*fps):
    ok,x=c.read()
    if not ok:break
    F.append(x)
h,w=F[0].shape[:2];k=1280/w;g=[cv2.resize(cv2.cvtColor(x,6),None,fx=k,fy=k,interpolation=3) for x in F];P=[np.eye(3)];Q=[0.]
for u,v in zip(g,g[1:]):
    p=cv2.goodFeaturesToTrack(u,900,.005,10);q,s,_=cv2.calcOpticalFlowPyrLK(u,v,p,None,winSize=(31,31),maxLevel=4);M,_=cv2.estimateAffinePartial2D(p[s==1],q[s==1],method=cv2.RANSAC,ransacReprojThreshold=float(sys.argv[6]));P.append(np.vstack([M,[0,0,1]])@P[-1])
    at=lambda f,z:cv2.remap(cv2.blur(f,(9,9)),z[s==1].reshape(-1,1,2).astype(np.float32),None,1).ravel()+1.;Q.append(Q[-1]+float(np.median(np.log(at(v,q)/at(u,p)))))
C=np.array([[w*k/2,h*k/2,1]]).T;V=np.array([[(m@C)[0,0],(m@C)[1,0],np.arctan2(m[1,0],m[0,0]),np.log(np.hypot(m[0,0],m[1,0]))] for m in P]);t=np.linspace(-1,1,len(V));S=np.stack([np.polyval(np.polyfit(t,V[:,j],int(deg)),t) for j in range(4)],1)
if len(sys.argv)>7:S=S.mean(0)+float(sys.argv[7])*(S-S.mean(0))      # a slower swing than the hand made
def mat(v):
    s,r=np.exp(v[3]),v[2];A=np.array([[s*np.cos(r),-s*np.sin(r)],[s*np.sin(r),s*np.cos(r)]]);return np.vstack([np.c_[A,v[:2]-A@C[:2,0]],[0,0,1]])
Z=[mat(s)@np.linalg.inv(mat(v)) for s,v in zip(S,V)];cor=np.array([[0,0,1],[w*k,0,1],[0,h*k,1],[w*k,h*k,1]]).T
def need(z):
    lo=1.
    while lo<2:
        U=np.linalg.inv(np.array([[lo,0,(1-lo)*C[0,0]],[0,lo,(1-lo)*C[1,0]],[0,0,1]])@z)@cor
        if U[0].min()>=0 and U[1].min()>=0 and U[0].max()<=w*k and U[1].max()<=h*k:return lo
        lo+=.005
    return lo
z=max(need(m) for m in Z);print('zoom',round(z,3));K=np.diag([1/k,1/k,1]);B=np.array([[z,0,(1-z)*C[0,0]],[0,z,(1-z)*C[1,0]],[0,0,1]])
e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709','-c:v','libx264','-crf','11','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=-1)
Q=np.exp(-np.array(Q)) if 'level' in sys.argv else np.ones(len(F));print('brightness',np.round(Q[::10],2))
for x,m,l in zip(F,Z,Q):
    if 'level' in sys.argv:v=x*np.float32(l/255);x=(255*np.where(v>.8,.8+.2*np.tanh((v-.8)/.2),v)).astype(np.uint8)      # bright parts bend, they do not burn
    e.stdin.write(cv2.warpAffine(x,(K@B@m@np.linalg.inv(K))[:2],(w,h),flags=cv2.INTER_LANCZOS4,borderMode=1).tobytes())
e.stdin.close();e.wait()
