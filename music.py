import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;DUR=12.2;N=int(SR*DUR);T0=13/30;BT=.4875;rng=np.random.default_rng(5)
L=np.zeros(N+SR*3);R=L.copy()
def add(x,t,g=1,p=0):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    x=x[:len(L)-i];L[i:i+len(x)]+=x*g*np.cos((p+1)*np.pi/4)*1.41;R[i:i+len(x)]+=x*g*np.sin((p+1)*np.pi/4)*1.41
tt=lambda d:np.arange(int(SR*d))/SR
def filt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
hz=lambda m:440*2**((m-69)/12)
def bell(m,d=1.1):
    t=tt(d);f=hz(m);return (np.sin(2*np.pi*f*t+1.6*np.exp(-9*t)*np.sin(2*np.pi*f*3.5*t))*np.exp(-3.6*t)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-6*t)+.12*np.sin(2*np.pi*5.4*f*t)*np.exp(-14*t))*np.minimum(1,t*600)
def gtr(m,d=.5,damp=.996):
    f=hz(m);p=int(SR/f);b=filt(rng.uniform(-1,1,p),5000,'low');n=int(SR*d);o=np.zeros(n);o[:p]=b
    for k in range(1,n//p+1):
        a=o[(k-1)*p:k*p];c=damp*.5*(a+np.roll(a,1));e=min(n,(k+1)*p);o[k*p:e]=c[:e-k*p]
    return o*np.minimum(1,(d-tt(d)[:n])*60)
def bass(m,d):
    t=tt(d);f=hz(m);return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.exp(-2.6*t)*np.minimum(1,t*250)*np.minimum(1,(d-t)*80)
def kick():
    t=tt(.28);return np.sin(2*np.pi*(48*t+ 11*(1-np.exp(-28*t))))*np.exp(-13*t)
def snare():
    t=tt(.2);return filt(rng.normal(0,1,len(t)),1500,'high')*np.exp(-22*t)*.5+np.sin(2*np.pi*190*t)*np.exp(-26*t)*.6
def hat(d=.05): t=tt(d*3);return filt(rng.normal(0,1,len(t)),8000,'high')*np.exp(-t/d*2.2)
def sleigh():
    t=tt(.22);x=sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*rng.uniform(.5,1) for f in (4200,5130,6240,7380,8450,9600))
    return (x*.2+filt(rng.normal(0,1,len(t)),6500,'high')*.25)*np.exp(-17*t)
def clap_pop(m): t=tt(.12);f=hz(m)*(1+.9*np.exp(-40*t)*-.5);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-32*t)
B=lambda b:T0+b*BT
sw=lambda b:b+(1/6 if abs(b%1-.5)<1e-6 else 0) # shuffle
def track():
    mel=[(0,76,1),(1,76,1),(2,76,2),(4,76,1),(5,76,1),(6,76,2),(8,76,1),(9,79,1),(10,72,1.5),(11.5,74,.5),(12,76,4),(16,79,1),(17,79,1),(18,77,1),(19,74,1),(20,72,4)]
    for b,m,d in mel:
        t=B(sw(b));add(bell(m+12,1.4),t,.17,.15);add(bell(m,1.2),t,.13,-.15);add(gtr(m,min(1.2,d*BT*1.05),.998),t,.32,-.1)
    for q in (22,): 
        for i,m in enumerate((72,76,79,84,88)): add(bell(m+12),B(q)+i*.07,.1,(i-2)*.25)
    ch={0:(48,[60,64,67]),1:(48,[60,64,67]),2:(48,[60,64,67]),3:(48,[60,64,69]),4:(43,[59,62,65]),5:(48,[60,64,69])}
    walk={0:[0,4,7,9],1:[12,9,7,4],2:[0,4,7,9],3:[12,9,7,8],4:[0,4,7,10],5:[0,7,9,7]}
    for bar in range(6):
        r,c=ch[bar]
        for k in range(4):
            b=bar*4+k
            add(bass(r-12+walk[bar][k],BT*.95),B(b),.33)
            add(kick(),B(b),.5 if k%2==0 else .25)
            if k%2: add(snare(),B(b),.34)
            for h in (0,.5): add(hat(),B(sw(b+h)),.07 if h==0 else .1,.35); 
            for h in (0,.5): add(sleigh(),B(sw(b+h)),.13 if h==0 else .07,-.35)
            for h in (.5,): 
                for i,m in enumerate(c): add(gtr(m,.16,.985),B(sw(b+h))+i*.004,.24,.45)
    for i,b in enumerate((-.85,-.66,-.33,-.17)): add(snare(),B(b),.13+.05*i); add(sleigh(),B(b),.1,-.3)
pops=[13,21,28,42,50,57,72,77,87,102,117]
def sfx(mg):
    sc=[60,62,64,67,69,72,74,76,79,81,84]
    for f,m in zip(pops,sc): add(clap_pop(m),f/30,.3 if mg else .2,0)
    t=tt(.9);add(filt(rng.normal(0,1,len(t)),6000,'high')*np.exp(-5*t),130/30,.09)
    for i in range(9): add(bell(84+[0,4,7,12,16,19,24,28,31][i],.5),130/30+i*.045,.045,(-1)**i*.5)
    if mg:
        def whoosh(d): t=tt(d);x=filt(rng.normal(0,1,len(t)),[500,4500],'band');return x*np.sin(np.pi*t/d)**2
        for f in pops[1:]: add(whoosh(.2),f/30-.19,.1)
        for b in (16,20,22): add(whoosh(.45),B(b)-.22,.16)
        for i in range(10): add(clap_pop(72+i),B(10+i*.2),.1)
        for i in range(11): add(clap_pop(64+i),B(13+i*.25),.1)
for mg in (0,1):
    L[:]=0;R[:]=0;rng=np.random.default_rng(5);track();sfx(mg)
    n=int(SR*1.1);t=np.arange(n)/SR;y=[]
    for ch in (L,R):
        ir=filt(rng.normal(0,1,n)*np.exp(-6.5*t),700,'high');ir/=np.sqrt((ir**2).sum());y.append(ch+.13*fftconvolve(ch,ir)[:len(ch)])
    y=np.array(y)[:,:N];y=np.tanh(y*1.5/np.percentile(np.abs(y),99.9)*.8);y*=np.minimum(1,(N-np.arange(N))/(SR*.35))
    sf.write(f'build/music_{"mg" if mg else "fiel"}.wav',(y*.89/np.abs(y).max()).T,SR)
