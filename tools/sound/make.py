# Every sound in the game, made here from noise, struck-metal and struck-wood models. Short, dry, outdoors. Most of the energy sits where a phone speaker can play it.
import numpy as np,json,base64,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=32000;R=np.random.default_rng(11);S={}
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b,o=2):return sosfilt(butter(o,[a/(SR/2),min(b,SR/2*.98)/(SR/2)],'band',output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f/(SR/2),output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
nz=lambda d:R.normal(0,1,int(d*SR))
def ex(d,t,a=.001):q=T(d);return np.exp(-q/t)*np.clip(q/a,0,1)
def mix(d,*L):
    o=np.zeros(int(d*SR))
    for at,x,g in L:
        i=int(at*SR);x=x[:max(0,len(o)-i)];o[i:i+len(x)]+=x*g
    return o
def modes(d,F,D,A):q=T(d);return sum(a*np.sin(6.2832*f*q+R.uniform(0,6.28))*np.exp(-q/t) for f,t,a in zip(F,D,A))
def out(x,wet=.18):  # open field: a few early slaps, a short tail
    n=int(.35*SR);ir=np.zeros(n);ir[0]=1
    for t,g in((.031,.35),(.057,.22),(.093,.16),(.151,.10)):ir[int(t*SR)]+=g*wet*3
    ir[1:]+=lp(R.normal(0,1,n-1),3500)*np.exp(-np.arange(n-1)/SR/.07)*wet*.05;return fftconvolve(x,ir)[:len(x)+n//2]
def drive(x,k=2):return np.tanh(x*k)/np.tanh(k)
def musket(big=1):
    d=.55;c=hp(nz(d),1500)*ex(d,.004)*1.6;b=bp(nz(d),420,2600)*ex(d,.045*big)*1.5;t=lp(nz(d),1300)*ex(d,.13*big)*.55;p=np.sin(6.28*np.cumsum(260*np.exp(-T(d)/.03)+95)/SR)*ex(d,.05)*.9;return out(drive(c+b+t+p,1.8),.35)
def cannon():
    d=1.15;f=70+210*np.exp(-T(d)/.045);b=drive(np.sin(6.2832*np.cumsum(f)/SR)*ex(d,.20),5)*.9;c=bp(nz(d),300,3200)*ex(d,.05)*1.5;t=lp(nz(d),900)*ex(d,.28)*1.1;return out(drive(b+c+t+hp(nz(d),1200)*ex(d,.006)*1.5,1.7),.30)
def blast():
    d=.9;b=drive(np.sin(6.2832*np.cumsum(90+160*np.exp(-T(d)/.05))/SR)*ex(d,.13),4)*.7;x=b+bp(nz(d),250,2400)*ex(d,.10,.003)*1.4+lp(nz(d),1000)*ex(d,.22,.01);
    for _ in range(26):x=mix(d,(0,x,1),(R.uniform(.12,.6),bp(nz(.03),900,5000)*ex(.03,.006),R.uniform(.1,.5)))  # earth coming down
    return out(drive(x,1.5),.2)
def steel(seed,lo=1900):
    r=np.random.default_rng(seed);d=.42;F=lo*np.array([1,1.41,1.93,2.37,2.94,3.71,4.4])*r.uniform(.97,1.03,7);x=modes(d,F,np.array([.11,.09,.075,.06,.05,.035,.03]),np.array([1,.8,.9,.6,.5,.4,.3]))*.45;s=bp(nz(d),2500,9000)*ex(d,.012)*1.6;k=bp(nz(d),500,1500)*ex(d,.018)*.9;return x*np.clip(T(d)/.0006,0,1)+s+k
def clash():return out(mix(.75,(0,steel(3),1),(.13,steel(5,2300),.75),(.235,steel(8,1700),.6)),.12)
def sword():return out(steel(12,2050),.12)
def step(v=1):d=.09;return (bp(nz(d),220,900)*ex(d,.018,.002)*1.3+bp(nz(d),1800,5200)*ex(d,.012,.003)*.55)*v
def boots(n=4,gap=.135,men=5):
    L=[];
    for i in range(n):
        for _ in range(men):L.append((i*gap+abs(R.normal(0,.011)),step(R.uniform(.5,1)),.6*(1.1 if i%2 else .9)))
        L.append((i*gap+.01,bp(nz(.05),2600,7000)*ex(.05,.01),.16))  # kit rattling
    return out(mix(n*gap+.12,*L),.10)
def hoofs():
    L=[]
    for g in range(3):
        for h in range(2):
            for k,o in enumerate((0,.062,.118)):
                d=.10;f=R.uniform(330,430)*(1.2 if k==2 else 1);x=modes(d,[f,f*1.9,f*3.1],[.022,.014,.008],[1,.6,.35])+bp(nz(d),250,1400)*ex(d,.014)*1.1;L.append((g*.215+o+h*.031+abs(R.normal(0,.006)),x,R.uniform(.6,1)*(1.25 if k==2 else 1)))
    return out(mix(.78,*L),.10)
def wood(f,d=.12):return modes(d,np.array([1,1.62,2.41,3.3])*f,[.028,.018,.012,.008],[1,.7,.5,.35])+bp(nz(d),f*1.5,f*6)*ex(d,.004)*1.2
def wheels():
    d=.75;q=T(d);am=.55+.45*np.abs(np.sin(6.28*5.2*q));r=bp(nz(d),180,900)*am*1.1*np.clip(q/.05,0,1)*np.clip((d-q)/.12,0,1);cr=np.sin(6.28*np.cumsum(300+70*np.sin(6.28*2.6*q)+18*lp(nz(d),40)*8)/SR);cr=bp(drive(cr*(1+.8*lp(nz(d),160)*4),3),350,2600)*np.exp(-((q-.36)/.13)**2)*.32
    return out(mix(d,(0,r,1),(0,cr,1),*[(t,wood(R.uniform(380,520)),.45) for t in(.05,.24,.43,.60)]),.10)
def splinter():
    L=[(0,wood(420,.2),1.3),(0,bp(nz(.12),700,5000)*ex(.12,.016),1.5)]
    for _ in range(20):L.append((R.exponential(.09),wood(R.uniform(600,2200),.07),R.uniform(.15,.6)))
    return out(mix(.6,*L),.12)
def thud():d=.28;return out(drive(np.sin(6.28*np.cumsum(120+170*np.exp(-T(d)/.02))/SR)*ex(d,.05),2.5)*.8+bp(nz(d),200,1300)*ex(d,.035)*1.1,.10)
def drop():return out(mix(.26,(0,thud()[:int(.2*SR)],.8),(.0,wood(330),.45)),.05)
def cloth():
    d=.42;q=T(d);e=np.sin(np.pi*np.clip(q/d,0,1))**1.5;x=nz(d);y=bp(x,350,1500)*e+bp(nz(d),1500,4200)*e*.4*(.6+.4*np.sin(6.28*15*q));return out(y,.08)
def wings():
    L=[]
    for t in(0,.23):d=.22;q=T(d);L.append((t,bp(nz(d),220,1100)*np.sin(np.pi*q/d)**2*1.5+lp(nz(d),2600)*np.exp(-((q-.10)/.018)**2)*.5,1))
    return out(mix(.5,*L),.10)
def tap():
    d=.16;return (bp(nz(d),1500,6500)*ex(d,.030)*.9+np.sin(6.28*205*T(d))*ex(d,.035)*.8+modes(d,[330,510],[.02,.014],[.5,.35]))
def drum():return out(mix(.36,(0,tap(),.55),(.075,tap(),.6),(.15,tap(),1)),.14)
def deep():d=.42;q=T(d);return out(drive(np.sin(6.28*np.cumsum(112+60*np.exp(-q/.03))/SR)*ex(d,.09)+.35*np.sin(6.28*236*q)*ex(d,.05),2.2)+bp(nz(d),400,2200)*ex(d,.012)*.8,.18)
def horn(notes=((0,.34,247),),br=1):
    L=[]
    for at,d,f in notes:
        q=T(d+.09);e=np.clip(q/.035,0,1)*np.clip((d+.09-q)/.09,0,1);ph=6.2832*np.cumsum(f*(1-.03*np.exp(-q/.025))*(1+.004*np.sin(6.28*5.5*q)))/SR;x=sum(np.sin(ph*k)*np.exp(-((k*f-620)/650)**2/2)*(1 if k<9 else .5) for k in range(1,13))*(.75+.25*e);L.append((at,(x*.35+bp(nz(d+.09),400,1800)*.05)*e,br))
    return out(mix(max(a+d for a,d,_ in notes)+.12,*L),.28)
def roar():
    d=.62;q=T(d);e=np.sin(np.pi*np.clip(q/d,0,1)**.6)**1.2;f=88+30*np.sin(np.pi*q/d)+lp(nz(d),30)*60;s=2*((np.cumsum(f)/SR)%1)-1;x=s*(1+1.2*lp(nz(d),110)*5)+nz(d)*.28;return out(drive((bp(x,320,620)*1.3+bp(x,800,1250)+bp(x,1700,2700)*.55)*e,2.2),.2)
def flame():d=.55;q=T(d);e=np.clip(q/.06,0,1)*np.exp(-np.clip(q-.1,0,9)/.16);return out((bp(nz(d),260,1500)*(1+.7*lp(nz(d),25)*6)+bp(nz(d),2000,6000)*.25)*e,.10)
def shout():
    d=.5;q=T(d);o=np.zeros(len(q))
    for _ in range(16):
        t0=abs(R.normal(0,.03));f=R.uniform(120,215);k=np.clip(q-t0,0,9);e=np.clip(k/.03,0,1)*np.exp(-np.clip(k-.12,0,9)/.09);s=2*((np.cumsum(f*(1+.18*np.exp(-k/.05)-.25*k))/SR+R.random())%1)-1;F=R.uniform(.92,1.1);o+=(bp(s,560*F,860*F)*1.2+bp(s,1100*F,1500*F)*.8+bp(s,2400*F,2900*F)*.3)*e
    return out(o*.2+bp(nz(d),700,2500)*np.exp(-((q-.09)/.09)**2)*.1,.22)
def tick():return bp(nz(.035),1800,6000)*ex(.035,.005)
def pick():return mix(.13,(0,step(.8),1),(.03,modes(.09,[2300,3400,5100],[.02,.015,.01],[.5,.4,.3]),.5))
def volley():
    return mix(.95,*[(t,musket(),R.uniform(.45,.9)) for t in np.sort(np.r_[0,R.uniform(.02,.33,5)])])
# ---- the tabletop set: wood, felt, brass and a plucked chime. Nothing louder than a piece being set down firmly.
def block(f,d=.22,t=1,w=1):  # a wooden base meeting a wooden board
    return modes(d,np.array([1,1.71,2.65,3.9])*f,np.array([.040,.022,.013,.008])*t,[1,.62,.34,.18])*np.clip(T(d)/.0008,0,1)+bp(nz(d),700,3200)*ex(d,.0035)*.9*w+drive(np.sin(6.28*np.cumsum(f*.42*(1+.5*np.exp(-T(d)/.008)))/SR)*ex(d,.035),1.6)*.55
def soft(x,f=3400):return lp(x,f)
def room(x,w=.10):  # a small panelled room
    n=int(.30*SR);ir=np.zeros(n);ir[0]=1
    for t,g in((.007,.30),(.013,.22),(.021,.17),(.034,.11)):ir[int(t*SR)]+=g*w*4
    ir[1:]+=lp(R.normal(0,1,n-1),2600)*np.exp(-np.arange(n-1)/SR/.06)*w*.05;return fftconvolve(x,ir)[:len(x)+n//2]
def place():return room(soft(block(395)))
def tock():return room(soft(mix(.30,(0,block(520,.2),1),(.012,block(690,.15),.6)),4200))
def topple_():return room(soft(mix(.62,(0,block(560,.16),.55),(.15,block(450,.2),1),(.235,block(610,.15),.55),(.30,block(560,.12),.34),(.345,block(640,.1),.2)),3800))
def felt():d=.20;q=T(d);return soft(bp(nz(d),300,1500)*np.sin(np.pi*np.clip(q/d,0,1))**2,1800)
def lift():return room(mix(.24,(0,felt(),.7),(.02,block(720,.1),.30)),.05)
def trot():
    L=[]
    for g in range(2):
        for k,o in enumerate((0,.085,.150)):L.append((g*.235+o,soft(block(R.uniform(600,680)*(1.18 if k==2 else 1),.12,.8,.4),3000),[.55,.6,1][k]))
    return room(mix(.55,*L))
def roll():
    d=.55;q=T(d);e=np.clip(q/.06,0,1)*np.clip((d-q)/.12,0,1);x=bp(nz(d),160,1100)*(.7+.3*np.sin(6.28*9*q))*e;return room(mix(d,(0,soft(x,1600),.9),*[(t,soft(block(330+30*k,.14,.8,.3),1800),.30) for k,t in enumerate((.06,.20,.34,.46))]),.06)
def sail():d=.42;q=T(d);return soft(bp(nz(d),260,1500)*np.sin(np.pi*np.clip(q/d,0,1))**1.8*(.8+.2*np.sin(6.28*11*q)),2200)
def beat():
    L=[]
    for t in(0,.21):d=.22;q=T(d);L.append((t,soft(bp(nz(d),180,900)*np.sin(np.pi*q/d)**2,1500),1))
    return room(mix(.46,*L),.05)
def breath():d=.55;q=T(d);e=np.clip(q/.10,0,1)*np.exp(-np.clip(q-.16,0,9)/.14);return soft(bp(nz(d),240,1700)*e*(1+.5*lp(nz(d),18)*6),2400)
def pluck(f,d=1.0,g=1):q=T(d);return (np.sin(6.2832*f*q)*np.exp(-q/.30)+.32*np.sin(6.2832*f*2.0*q)*np.exp(-q/.16)+.13*np.sin(6.2832*f*5.4*q)*np.exp(-q/.035)+.10*np.sin(6.2832*f*3.0*q)*np.exp(-q/.09))*np.clip(q/.002,0,1)*g+bp(nz(d),900,3000)*ex(d,.003)*.12
def notes(*L):return room(mix(max(t for t,_,_ in L)+1.0,*[(t,pluck(f),g) for t,f,g in L]),.16)
def brass():return room(modes(.75,[1046,1571,2213,2890,3702],[.16,.12,.08,.05,.03],[1,.55,.4,.22,.12])*np.clip(T(.75)/.001,0,1)+bp(nz(.75),1500,5000)*ex(.75,.006)*.35,.12)
def tom():d=.5;q=T(d);return room(drive(np.sin(6.28*np.cumsum(128+70*np.exp(-q/.03))/SR)*ex(d,.10,.002)+.4*np.sin(6.28*262*q)*ex(d,.05),1.8)+soft(bp(nz(d),300,1500)*ex(d,.012),1800)*.4,.12)
def toms():t=tom();return mix(.85,(0,t,.55),(.17,t,.7),(.34,t,1))
def hearth():  # eight seconds of a quiet fire, joined end to end
    d=8.;x=lp(nz(d),420)*.10*(1+.35*lp(nz(d),.9)*30);
    for _ in range(46):
        t=R.uniform(0,d-.1);x=mix(d,(0,x,1),(t,bp(nz(.05),R.uniform(500,1100),R.uniform(1800,4200))*ex(.05,R.uniform(.002,.009)),R.lognormal(-1.6,.7)))
    n=int(.4*SR);r=np.linspace(0,1,n);x[:n]=x[:n]*r+x[-n:]*(1-r);return x[:-n]
S=dict(pick=lift(),tick=soft(block(980,.05,.5,.2),3000),land=place(),tock=tock(),fall=topple_(),thud=room(soft(block(240,.24,1.2,.5),1500)),trot=trot(),roll=roll(),sail=sail(),beat=beat(),breath=breath(),brass=brass(),tom=tom(),toms=toms(),
 check=notes((0,587,.8),(.16,466,1)),sad=notes((0,440,.8),(.22,370,.8),(.46,294,1)),win=notes((0,392,.6),(.11,494,.65),(.22,587,.7),(.33,784,1)),good=notes((0,587,.7),(.10,784,1)),hearth=hearth())
lev=dict(pick=.45,tick=.22,land=.85,tock=.95,fall=.95,thud=.7,trot=.72,roll=.62,sail=.45,beat=.55,breath=.6,brass=.6,tom=.65,toms=.7,check=.8,sad=.65,win=.8,good=.65,hearth=.16)
pos={};buf=[np.zeros(int(.05*SR))];mk=np.zeros(int(.10*SR));mk[:int(.004*SR)]=.95;buf.append(mk);at=.15;pk=[]
for n,x in S.items():
    f=hp(x,350,4);e=np.sqrt(fftconvolve(f*f,np.ones(int(.05*SR))/int(.05*SR))[:len(f)].max());y=x/e*.27*lev[n];y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.27*np.tanh((np.abs(y)-.7)/.27)),y);q=np.abs(y)>.002;y=y if n=='hearth' else y[:np.nonzero(q)[0].max()+1];y[-200:]*=np.linspace(1,0,min(200,len(y))) if n!='hearth' else 1;f=hp(y,350,4);pk.append((n,round(len(y)/SR,2),round(float(np.abs(y).max()),2),round(20*np.log10(np.sqrt(fftconvolve(f*f,np.ones(1600)/1600).max())+1e-9),1)));pos[n]=[round(at-.05,4),round(len(y)/SR,3)];buf+= [y,np.zeros(int(.06*SR))];at+=len(y)/SR+.06
x=np.concatenate(buf);open('/tmp/s.raw','wb').write((np.clip(x,-1,1)*32767).astype('<i2').tobytes());subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','/tmp/s.raw','-b:a','72k','/tmp/s.mp3'],check=True)
d=open('/tmp/s.mp3','rb').read();json.dump({'at':pos,'mp3':base64.b64encode(d).decode()},open(sys.argv[1] if len(sys.argv)>1 else 'sounds.json','w'));print('seconds',round(at,1),'KB',len(d)//1024);[print(*p) for p in pk]
