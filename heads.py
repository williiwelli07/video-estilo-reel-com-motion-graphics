import cv2,numpy as np
from scipy import ndimage as nd
P=dict(
calico=dict(p=[(1.55,1.2),(1.95,.32),(2.7,.08),(3.4,.2),(3.85,.75),(4.3,1.4),(6.2,1.8),(8.6,1.1),(8.6,1.7),(7.5,3.4),(7.45,4.6),(7.25,5.6),(6.95,6.6),(6.9,7.5),(6.2,8.7),(4.7,9.5),(2.9,9.5),(1.5,8.6),(.95,7.3),(.9,5),(1.1,2.5)],e=[(4.1,4.1),(6.5,4.6)],w=6.3,cx=4.3,rot=.45),
tabby=dict(p=[(.5,.2),(1.6,.2),(2.4,1.0),(3.1,2.2),(3.6,2.5),(4.3,2.62),(5,2.45),(5.4,2.15),(6.2,1.2),(7.4,.3),(7.7,1),(7.4,2.5),(7,3.6),(7.12,4.6),(7.05,5.6),(6.8,6.8),(6.3,8),(5.6,8.8),(4.5,9.2),(3.2,8.9),(2,8.1),(1.3,7),(.85,5.5),(.9,4)],e=[(3.3,4.85),(6.1,4.8)],w=6.0,cx=4.1,rot=1),
siamese=dict(p=[(1.1,.8),(2.5,2.1),(4.5,2.3),(6.9,2.3),(6.9,2.9),(5.9,3.55),(5.8,4.4),(5.7,5.2),(5.4,6),(5.35,6.8),(4.95,7.6),(4.1,8.15),(3.1,8.3),(2.0,8.0),(1.25,7.3),(.92,6.3),(.85,5.3),(.9,3.3)],e=[(2.5,3.5),(4.6,3.95)],w=5.5,cx=3.45,rot=1),
tabby2=dict(p=[(.4,.6),(1.9,.7),(3.2,1.95),(4.2,1.68),(5.3,1.5),(6.5,1.55),(7.3,1.75),(8.6,.6),(9.2,1.5),(9.1,3.5),(9,5.2),(8.5,6.2),(7.3,7.1),(5.5,7.6),(3.7,7.3),(2.3,6.4),(1.4,5.2),(1.4,4.4),(.6,2.5)],e=[(3.75,2.75),(7,2.6)],w=7.5,cx=5.2,rot=1),
white2=dict(p=[(.2,.3),(2.5,1.6),(4.5,.9),(6.1,.95),(7.0,.45),(7.6,.14),(8.15,.2),(8.4,.75),(8.5,2),(8.5,4.5),(8.35,6.2),(8.2,7.5),(7.4,8.7),(6,9.4),(4.4,9.3),(3.2,8.7),(2.65,7.9),(2,6.75),(1.6,5.5),(1.3,4.4),(1.2,3)],e=[(2.4,4.35),(6.2,3.55)],w=6.7,cx=4.8,rot=.8),
white=dict(p=[(-.2,.2),(1,.4),(2.2,1.9),(4,1.9),(5.6,2.1),(7.1,1.2),(7.9,1),(7,3.3),(6.85,4.5),(6.4,6.2),(5.8,6.95),(5.15,7.6),(4.4,8.3),(3.5,8.7),(2.3,8.6),(1.35,7.8),(1,6.3),(.55,5),(.5,3.7)],e=[(2.6,4.2),(5.3,4.3)],w=6.1,cx=3.75,rot=1))
def smooth(p,n=16):
    p=np.array(p,float);N=len(p);o=[]
    for i in range(N):
        a,b,c,d=p[i-1],p[i],p[(i+1)%N],p[(i+2)%N]
        for t in np.linspace(0,1,n,endpoint=False):
            o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
W,H,FW=900,1060,640
for n,d in P.items():
    im=cv2.imread(f'mat/{n}_rgb.png').astype(np.float32);a=cv2.imread(f'mat/{n}_a.png',0).astype(np.float32)/255
    u=max(im.shape[:2])/10
    m=np.zeros(a.shape,np.uint8);cv2.fillPoly(m,[np.round(smooth(d['p'])*u*8).astype(np.int32)],255,cv2.LINE_AA,3)
    a=np.clip((a-.25)/.7,0,1)*cv2.GaussianBlur(m,(0,0),max(1,u*.02))/255
    lab,k=nd.label(a>.3);
    if k>1: a[(lab!=1+np.argmax(nd.sum(a>.3,lab,range(1,k+1))))&(lab>0)]=0
    # colour decontamination: spread solid fur colours outwards
    idx=nd.distance_transform_edt(a<.97,return_distances=False,return_indices=True)
    im=im[idx[0],idx[1]]
    if n=='siamese':
        im=im*np.array([.86,1.02,1.08],np.float32); im=((im/255-.5)*1.3+.5)*255
    if n=='white2': im=im*np.array([.95,1.06,1.03],np.float32)*1.04
    if n=='white': im=im*np.array([1.06,1.0,.98],np.float32)
    if n=='calico': im=im*np.array([1.18,1.02,.97],np.float32)*1.05
    if n in('tabby','tabby2'): im=np.power(np.clip(im/255,0,1),.82)*255
    im=np.clip(im,0,255)
    e=np.array(d['e'])*u; ang=np.degrees(np.arctan2(*(e[1]-e[0])[::-1]))*d['rot']
    s=FW/(d['w']*u); c=(d['cx']*u,e[:,1].mean())
    M=cv2.getRotationMatrix2D(c,ang,s); M[0,2]+=W/2-c[0]; M[1,2]+=490-c[1]
    f=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA
    if s<.75: # prefilter
        g=cv2.GaussianBlur(im,(0,0),.4/s)
    else: g=im
    r=cv2.warpAffine(np.clip(g,0,255),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); al=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)
    if n=='siamese':
        r=cv2.bilateralFilter(np.clip(r,0,255).astype(np.float32),9,14,7); r=r+.9*(r-cv2.GaussianBlur(r,(0,0),4)); al=np.clip((cv2.GaussianBlur(al,(0,0),4)-.35)/.3,0,1)
    cv2.imwrite(f'heads/{n}.png',np.dstack([np.clip(r,0,255),np.clip(al,0,1)*255]).astype(np.uint8)); print(n,'scale',round(s,2))
T=[]
for i,n in enumerate(P):
    z=cv2.imread(f'heads/{n}.png',-1).astype(float);al=z[...,3:]/255
    bg=np.full((H,W,3),(60,40,200) if i%2 else (0,0,0),float); T.append(cv2.resize((z[...,:3]*al+bg*(1-al)).astype(np.uint8),(540,636),interpolation=cv2.INTER_AREA))
cv2.imwrite('heads/sheet.jpg',np.vstack([np.hstack(T[:3]),np.hstack(T[3:])]))
