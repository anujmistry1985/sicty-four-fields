# The score: slow, low and original. Eight chords of eight seconds for bowed strings, a far choir, one lone viol and a war drum. It loops without a seam.
import numpy as np,json,base64,subprocess,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
SR=32000;R=np.random.default_rng(4);BAR=4.0;N=int(64*SR);TAIL=int(5*SR);o=np.zeros(N+TAIL);dry=np.zeros(N+TAIL)
def bp(x,a,b,n=2):return sosfilt(butter(n,[a/(SR/2),b/(SR/2)],'band',output='sos'),x)
def lp(x,f,n=2):return sosfilt(butter(n,f/(SR/2),output='sos'),x)
nt=lambda s:440*2**(({'C':-9,'D':-7,'E':-5,'F':-4,'G':-2,'A':0,'B':2}[s[0]]+(1 if '#' in s else -1 if 'b' in s else 0)+12*(int(s[-1])-4))/12)
def saw(f,d,vib=.003,rate=5.1,drift=1):
    q=np.arange(int(d*SR))/SR;w=f*(1+vib*np.sin(6.2832*rate*q+R.uniform(0,6.28))*np.clip(q/.9,0,1)+.0016*drift*lp(R.normal(0,1,len(q)),1.5)*60);return 2*((np.cumsum(w)/SR+R.random())%1)-1,q
def env(q,d,a,r):return np.clip(q/a,0,1)**1.3*np.clip((d-q)/r,0,1)**1.2
def strings(f,d,g=1,a=1.1,r=1.6,n=4):
    y=0
    for _ in range(n):x,q=saw(f*(1+R.uniform(-.0035,.0035)),d);y=y+x*(1+.10*lp(R.normal(0,1,len(q)),7)*18)
    b=lp(y,420)*.55+bp(y,420,1050)*.75+bp(y,1400,2300)*.16;return b*env(q,d,a,r)*g/n
def choir(f,d,g=1,n=7):
    y=0
    for _ in range(n):x,q=saw(f*(1+R.uniform(-.006,.006)),d,.006,R.uniform(4.6,5.6));y=y+x
    return (bp(y,560,820)*1.0+bp(y,980,1250)*.55+bp(y,2400,2900)*.10+lp(y,330)*.18)*env(q,d,1.8,2.2)*g/n
def viol(f,d,g=1,to=None):
    x,q=saw(1.,d,.0);k=np.clip((q-.0)/.14,0,1);b=f*(1-.035*np.exp(-q/.07));v=.0075*np.sin(6.2832*5.25*q+1)*np.clip((q-.5)/.8,0,1);ph=np.cumsum(b*(1+v))/SR;s=2*(ph%1)-1;s=s*(1+.14*lp(R.normal(0,1,len(q)),14)*14);return (bp(s,300,620)*.7+bp(s,900,1500)*.65+bp(s,2300,3400)*.22+lp(s,300)*.25+bp(R.normal(0,1,len(q)),1500,4200)*.02)*env(q,d,.18,.55)*g
def drum(g=1,f=62):
    q=np.arange(int(1.6*SR))/SR;ph=6.2832*np.cumsum(f*(1+1.3*np.exp(-q/.035)))/SR;return (np.tanh(np.sin(ph)*np.exp(-q/.34)*2.4)*.8+np.sin(6.28*178*q)*np.exp(-q/.07)*.35+bp(R.normal(0,1,len(q)),180,900)*np.exp(-q/.05)*.9+bp(R.normal(0,1,len(q)),900,2600)*np.exp(-q/.012)*.35)*g
def put(at,x,wet=1.,dr=1.):
    i=int(at*SR);x=x[:len(o)-i];o[i:i+len(x)]+=x*wet;dry[i:i+len(x)]+=x*dr
#      bass       inner voices            choir
CH=[(('D2','A2'),('D3','F3'),('A3','D4')),(('D2','Bb2'),('D3','G3'),('Bb3','D4')),(('C2','G2'),('E3','G3'),('G3','C4')),(('A1','A2'),('C3','E3'),('A3','E4')),
    (('Bb1','F2'),('D3','F3'),('Bb3','F4')),(('F2','C3'),('F3','A3'),('A3','C4')),(('G1','G2'),('Bb2','D3'),('G3','Bb3')),(('A1','A2'),('D3','E3'),('A3','D4'))]
for i,(b,m,c) in enumerate(CH):
    t=i*8.
    for k,f in enumerate(b):put(t,strings(nt(f),9.2,[.95,.70][k],1.0,1.6,3))
    for f in m:put(t+.25,strings(nt(f),8.9,.42,1.7,1.9,4))
    lvl=[.0,.16,.22,.30,.42,.46,.38,.22][i]
    if lvl:
        for f in c:put(t+.4,choir(nt(f),8.8,lvl))
# the lone viol: two phrases, a question and its answer
for at,f,d in((9.,'A3',3.6),(12.4,'Bb3',1.9),(14.,'A3',2.4),(16.2,'G3',3.4),(19.4,'E3',1.9),(21.,'G3',3.2),(24.4,'A3',5.6),(34.,'D4',3.4),(37.2,'C4',1.5),(38.5,'Bb3',2.0),(40.3,'C4',3.2),(43.3,'A3',2.3),(45.3,'F3',2.9),(48.3,'G3',3.3),(51.4,'Bb3',1.5),(52.7,'A3',1.5),(54.,'G3',2.2),(56.,'E3',2.6),(58.4,'D3',5.0)):put(at,viol(nt(f),d,.62),1.2,.75)
# the drum: sparse, like something coming
for at,g in((0,.9),(5.,.4),(8,.8),(16,.85),(21,.45),(24,.8),(29.3,.4),(30.,.55),(32,1),(35,.5),(38.,.55),(40,.95),(43,.5),(46,.55),(48,1),(51,.55),(54,.5),(55,.6),(56,.85),(61,.4),(62.6,.4)):put(at,drum(g),.55,1.)
n=int(4.6*SR);q=np.arange(n)/SR;ir=R.normal(0,1,n)*np.exp(-q/.95)*np.clip(q/.03,0,1);ir=lp(ir,2400);ir=ir-lp(ir,140);ir/=np.sqrt((ir**2).sum());w=fftconvolve(o,ir)[:N+TAIL];x=dry*.80+w*.62
x[:TAIL]+=x[N:N+TAIL];x=x[:N]                                 # the tail of the end rings into the beginning
z=np.tile(x,3);z=z-lp(z,42);z=z-.50*lp(z,170);x=z[N:2*N];x=x/np.abs(x).max()*1.7;x=np.tanh(x)/np.tanh(1.7)*.86
f=sosfilt(butter(4,350/(SR/2),'high',output='sos'),x);print('rms',20*np.log10(np.sqrt((x**2).mean())),'above 350 Hz',20*np.log10(np.sqrt((f**2).mean())),'seam',abs(x[0]-x[-1]))
import scipy.io.wavfile as wf;wf.write('/tmp/score.wav',SR,(x*32767).astype('<i2'))
# a second of itself either side, so a decoder's padding never shows at the join
y=np.concatenate([x[-SR:],x,x[:SR]]);(y*32767).astype('<i2').tofile('/tmp/sc.raw');subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','/tmp/sc.raw','-b:a','56k','/tmp/score.mp3'],check=True);d=open('/tmp/score.mp3','rb').read();json.dump(dict(len=64.0,pre=1.0,mp3=base64.b64encode(d).decode()),open('/home/claude/war/score.json','w'));print(len(d)//1024,'KB')
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;plt.figure(figsize=(14,4));plt.specgram(x,NFFT=2048,Fs=SR,noverlap=1024,vmin=-120);plt.ylim(0,4000);plt.savefig('/tmp/score.png')
