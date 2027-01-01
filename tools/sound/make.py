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
# ---- the living diorama: grass underfoot, light armour, breath, water and birds. Nothing cracks or bangs.
def field(x,w=.10):  # out of doors, close by
    n=int(.25*SR);ir=np.zeros(n);ir[0]=1
    for t,g in((.024,.16),(.049,.10),(.083,.06)):ir[int(t*SR)]+=g*w*6
    ir[1:]+=lp(R.normal(0,1,n-1),2200)*np.exp(-np.arange(n-1)/SR/.05)*w*.03;return fftconvolve(x,ir)[:len(x)+n//2]
def foot():
    d=.13;q=T(d);g=bp(nz(d),500,3200)*np.sin(np.pi*np.clip(q/.075,0,1))**2*.55;t=np.sin(6.28*np.cumsum(150+90*np.exp(-q/.01))/SR)*ex(d,.022,.003)*.9;k=modes(d,[3100,4300],[.012,.008],[.10,.07]);return field(soft(g+t+k,4200),.05)
def stomp():
    d=.34;q=T(d);return field(soft(drive(np.sin(6.28*np.cumsum(88+90*np.exp(-q/.02))/SR)*ex(d,.075,.004),2.2)*.9+np.sin(6.28*210*q)*ex(d,.04,.004)*.4+bp(nz(d),250,1500)*ex(d,.045,.006)*.7,2400),.08)
def gallop():
    L=[]
    for g in range(3):
        for k,o in enumerate((0,.075,.140)):
            d=.14;q=T(d);x=np.sin(6.28*np.cumsum(170+120*np.exp(-q/.008))/SR)*ex(d,.024,.002)+bp(nz(d),400,2200)*ex(d,.020,.003)*.6+modes(d,[620],[.012],[.3]);L.append((g*.235+o+abs(R.normal(0,.004)),soft(x,3000),[.6,.65,1][k]*(1-.12*g)))
    return field(mix(.80,*L),.07)
def clash_():
    r=lambda f,g:modes(.40,f*np.array([1,1.42,1.95,2.71,3.3]),[.085,.065,.05,.03,.02],np.array([1,.7,.6,.4,.25])*g)*np.clip(T(.40)/.0015,0,1)
    return field(soft(mix(.50,(0,r(1480,.5),1),(.012,r(1910,.4),.7),(.0,bp(nz(.06),900,4200)*ex(.06,.007),.7),(0,np.sin(6.28*np.cumsum(140+140*np.exp(-T(.16)/.015))/SR)*ex(.16,.035),.9)),5200),.10)
def gone():  # lights going up
    L=[(0,bp(nz(.7),1500,5200)*np.sin(np.pi*np.clip(T(.7)/.7,0,1))**2*.10,1)]
    for k,f in enumerate((1175,1397,1568,1865,2093,2349)):L.append((.03+k*.052,modes(.6,[f,f*2.01],[.13,.05],[1,.3])*np.clip(T(.6)/.004,0,1),.5-.05*k))
    return field(mix(.95,*L),.14)
def fallen():
    d=.36;return field(mix(d,(0,soft(bp(nz(.2),350,1800)*np.sin(np.pi*T(.2)/.2)**2,2400),.6),(.13,thud()[:int(.22*SR)],.7),(.16,modes(.12,[2300,3150],[.02,.015],[.2,.14]),1)),.08)
def ready():  # it steps up
    return field(mix(.30,(0,soft(bp(nz(.16),700,3600)*np.sin(np.pi*T(.16)/.16)**2,4200),.8),(.05,modes(.2,[1760,2640],[.05,.03],[.30,.14])*np.clip(T(.2)/.003,0,1),1)),.05)
def swish():d=.26;q=T(d);return field(bp(nz(d),1400,5200)*np.sin(np.pi*np.clip(q/d,0,1))**3,.05)
def splash():
    d=.36;q=T(d);x=bp(nz(d),700,3800)*np.clip(q/.008,0,1)*np.exp(-q/.055)*.9+bp(nz(d),300,1100)*ex(d,.04,.004)*.7
    for _ in range(9):
        t=R.uniform(.03,.26);b=T(.035);x=mix(d,(0,x,1),(t,np.sin(6.28*np.cumsum(R.uniform(700,1500)*(1+1.5*b/.035))/SR)*np.sin(np.pi*b/.035)**2,R.uniform(.06,.2)))
    return field(soft(x,4200),.05)
def crowd(L,d,w=.10):return field(soft(mix(d,*L),4200),w)
def tramp():  # one step taken by many
    return crowd([(abs(R.normal(0,.020)),foot()[:int(.13*SR)],R.uniform(.35,.8)) for _ in range(11)],.24,.08)
def melee():  # blades, shields and feet, some way off
    L=[]
    for _ in range(9):
        t=R.uniform(0,.42);f=R.uniform(1150,2300);L.append((t,modes(.20,f*np.array([1,1.43,1.97,2.6]),[.045,.034,.024,.015],[1,.65,.45,.3])*np.clip(T(.20)/.002,0,1),R.uniform(.10,.26)));
        if _%2:L.append((R.uniform(0,.45),soft(thud()[:int(.18*SR)],1500),R.uniform(.25,.5)))
    for _ in range(12):L.append((R.uniform(0,.5),foot()[:int(.13*SR)],R.uniform(.2,.5)))
    return crowd(L,.72,.12)
def volley_():
    L=[]
    for _ in range(12):
        t=abs(R.normal(0,.045));d=.08;L.append((t,modes(d,[R.uniform(240,330),R.uniform(520,640)],[.018,.010],[1,.5]),.45));d=.30;q=T(d);L.append((t+.03,bp(nz(d),1800,5200)*np.sin(np.pi*np.clip(q/d,0,1))**2*np.exp(-q/.16),.28))
    return crowd(L,.55,.10)
def cheer_():return field(soft(shout(),2600),.16)
def trumpet_():
    d=.85;q=T(d);e=np.clip(q/.05,0,1)*np.clip((d-q)/.25,0,1);f=330*(1+.55*np.clip(q/.18,0,1)-.30*np.clip((q-.45)/.4,0,1))+lp(nz(d),35)*90;s=2*((np.cumsum(f)/SR)%1)-1;s=s*(1+.5*np.sin(6.28*31*q));return field(soft((bp(s,420,900)+bp(s,1100,2400)*.7+bp(nz(d),700,2600)*.12)*e,3000),.18)
def outdoors():  # water nearby and a few birds, joined end to end
    d=11.;q=T(d);w=bp(nz(d),420,1500)*.10*(1+.5*lp(nz(d),3)*18)+bp(nz(d),1500,3600)*.035*(1+.6*lp(nz(d),6)*12)
    for _ in range(70):
        t=R.uniform(0,d-.1);f=R.uniform(500,1300);b=T(.05);w=mix(d,(0,w,1),(t,np.sin(6.28*np.cumsum(f*(1+1.6*b/.05))/SR)*np.sin(np.pi*b/.05)**2,R.uniform(.02,.07)))
    for t0,f,n in((1.1,3100,4),(3.6,2500,2),(5.2,3500,5),(7.9,2700,3),(9.3,3200,3)):
        for k in range(n):
            b=T(.085);ph=6.28*np.cumsum(f*(1+.16*np.sin(np.pi*b/.085*1.4+k)))/SR;w=mix(d,(0,w,1),(t0+k*.135+R.uniform(-.01,.01),np.sin(ph)*np.sin(np.pi*b/.085)**2,.075*R.uniform(.6,1)))
    n=int(.5*SR);r=np.linspace(0,1,n);w[:n]=w[:n]*r+w[-n:]*(1-r);return w[:-n]
# ---- the grim set: iron, horn, wind and crows
def hall(x,t=1.1,w=.5,d=1.6):  # a valley of stone
    n=int(d*SR);ir=lp(R.normal(0,1,n),2600)*np.exp(-np.arange(n)/SR/(t/3))*np.clip(np.arange(n)/SR/.02,0,1);ir/=np.sqrt((ir**2).sum());y=fftconvolve(x,ir);o=np.zeros(len(y));o[:len(x)]=x;return o+y*w
def bell():  # one toll, heard across a valley
    d=3.4;f=233.;x=modes(d,f*np.array([.5,1,1.19,1.5,2.0,2.52,3.01,4.1]),[1.5,1.3,.9,.7,.6,.35,.25,.12],[.5,1,.7,.5,.75,.4,.3,.2])*np.clip(T(d)/.003,0,1)*.3+bp(nz(d),500,2600)*ex(d,.012)*.35;return hall(x,1.4,.35)
def warhorn(f=147.,d=1.5,rise=0.):  # a great curved horn, a little rough
    q=T(d);e=np.clip(q/.16,0,1)*np.clip((d-q)/.35,0,1);g=f*(1+rise*np.clip((q-.45)/.08,0,1))*(1-.04*np.exp(-q/.05))*(1+.003*np.sin(6.28*4.6*q));ph=6.2832*np.cumsum(g)/SR;x=sum(np.sin(ph*k+.3*k)*np.exp(-((k*f-560)/520)**2/2) for k in range(1,18));return hall((np.tanh(x*.7*(.5+.5*e))+bp(nz(d),300,1500)*.10)*e,1.3,.45)
def caw(f=620):
    d=.30;q=T(d);e=np.clip(q/.02,0,1)*np.exp(-np.clip(q-.14,0,9)/.05);s=2*((np.cumsum(f*(1+.10*np.sin(np.pi*q/d)-.25*q))/SR)%1)-1;s=s*(1+.8*np.sin(6.28*78*q));return (bp(s,900,1700)*1.1+bp(s,2000,3300)*.5+bp(nz(d),1200,3200)*.25)*e
def moor():  # wind over open ground, and crows a long way off; joined end to end
    d=14.;q=T(d);g=.55+.45*np.sin(6.2832*q*2/d+1)*np.sin(6.2832*q*3/d);w=bp(nz(d),260,900)*g*.30+bp(nz(d),700,1900)*g**2*.16
    for f,a in((430,.30),(655,.18),(910,.10)):w+=bp(nz(d),f*.985,f*1.015)*g**2*a*2.2
    for t0,f,n in((2.2,610,3),(6.1,560,2),(9.4,680,2),(11.2,590,1)):
        for k in range(n):c=lp(caw(f*R.uniform(.96,1.05)),2600);w=mix(d,(0,w,1),(t0+k*.42+R.uniform(0,.05),c,.10*R.uniform(.6,1)))
    n=int(.9*SR);r=np.linspace(0,1,n);w[:n]=w[:n]*r+w[-n:]*(1-r);return w[:-n]
def low_strings(N,d):  # a few bowed notes
    q=T(d);o=np.zeros(len(q))
    for at,f,l in N:
        k=np.clip(q-at,0,9);e=np.clip(k/.09,0,1)*np.clip((at+l-q)/.22,0,1)*(q>=at)
        for c in(-.004,0,.0035):s=2*((np.cumsum(f*(1+c)*(1+.004*np.sin(6.28*5.3*q)))/SR)%1)-1;o+=(bp(s,300,900)+bp(s,900,2200)*.45+lp(s,300)*.4)*e*.3
    return hall(o,1.1,.35)
S=dict(pick=ready(),tick=soft(bp(nz(.05),1500,5200)*ex(.05,.008,.002)+modes(.05,[1900],[.012],[.8]),5200),foot=foot(),stomp=stomp(),trot=gallop(),clash=clash_(),splash=splash(),tramp=tramp(),melee=melee(),arrows=volley_(),cheer=cheer_(),trumpet=trumpet_(),fall=fallen(),gone=gone(),thud=field(soft(thud(),1700),.06),sail=field(sail(),.05),beat=field(beat(),.05),breath=field(breath(),.08),steel=field(mix(.6,(0,swish(),.8),(.05,modes(.5,[2093,3140,4200],[.16,.10,.06],[.5,.3,.2])*np.clip(T(.5)/.004,0,1),.8)),.1),tom=tom(),toms=toms(),
 check=warhorn(156,.75,-.06),sad=low_strings([(0,220,.5),(.42,207.65,.5),(.84,146.8,.9)],1.9),win=mix(2.9,(0,warhorn(147,1.0),.8),(.34,warhorn(220,1.5),1)),good=warhorn(147,1.1,.5),bell=bell(),outdoors=moor())
lev=dict(pick=.45,tick=.22,foot=.42,stomp=.85,trot=.80,clash=.80,splash=.55,tramp=.42,melee=.62,arrows=.55,cheer=.50,trumpet=.60,fall=.65,gone=.50,thud=.65,sail=.50,beat=.65,breath=.7,steel=.55,tom=.6,toms=.65,check=.62,sad=.55,win=.66,good=.60,bell=.75,outdoors=.20)
pos={};buf=[np.zeros(int(.05*SR))];mk=np.zeros(int(.10*SR));mk[:int(.004*SR)]=.95;buf.append(mk);at=.15;pk=[]
for n,x in S.items():
    f=hp(x,350,4);e=np.sqrt(fftconvolve(f*f,np.ones(int(.05*SR))/int(.05*SR))[:len(f)].max());y=x/e*.27*lev[n];y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.27*np.tanh((np.abs(y)-.7)/.27)),y);q=np.abs(y)>.002;y=y if n=='outdoors' else y[:np.nonzero(q)[0].max()+1];y[-200:]*=np.linspace(1,0,min(200,len(y))) if n!='outdoors' else 1;f=hp(y,350,4);pk.append((n,round(len(y)/SR,2),round(float(np.abs(y).max()),2),round(20*np.log10(np.sqrt(fftconvolve(f*f,np.ones(1600)/1600).max())+1e-9),1)));pos[n]=[round(at-.05,4),round(len(y)/SR,3)];buf+= [y,np.zeros(int(.06*SR))];at+=len(y)/SR+.06
x=np.concatenate(buf);open('/tmp/s.raw','wb').write((np.clip(x,-1,1)*32767).astype('<i2').tobytes());subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','/tmp/s.raw','-b:a','72k','/tmp/s.mp3'],check=True)
d=open('/tmp/s.mp3','rb').read();json.dump({'at':pos,'mp3':base64.b64encode(d).decode()},open(sys.argv[1] if len(sys.argv)>1 else 'sounds.json','w'));print('seconds',round(at,1),'KB',len(d)//1024);[print(*p) for p in pk]
