import sys
import numpy as np,cv2,onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4
s=ort.InferenceSession('models/birefnet.onnx',so)
inp=s.get_inputs()[0].name
# name: (file, crop box for head region)
K=1.288
B=dict(calico=('calico',(200,0,960,800),K),tabby=('tabby',(180,600,1000,1600),K),siamese=('siamese',(0,120,330,500),1),
 tabby2=('duo',(360,500,1080,1126),K),white2=('duo',(820,0,1990,1126),K),white=('white',(0,20,828,1250),1))
C={n:(f,tuple(int(v*k) for v in b)) for n,(f,b,k) in B.items() if n in sys.argv[1:]}
for n,(f,(x0,y0,x1,y1)) in C.items():
    im=cv2.imread(f'src/{f}.jpg'); 
    if n==f=='calico' : print(im.shape)
    c=im[y0:y1,x0:x1]
    t=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.
    t=((t-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    o=s.run(None,{inp:t})[-1].squeeze(); o=1/(1+np.exp(-o))
    a=cv2.resize(o,(c.shape[1],c.shape[0]))
    a=(a*255).clip(0,255).astype(np.uint8)
    cv2.imwrite(f'mat/{n}_rgb.png',c); cv2.imwrite(f'mat/{n}_a.png',a); print(n,c.shape,im.shape)
