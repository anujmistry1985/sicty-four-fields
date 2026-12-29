import units as U
from units import *
# surface kinds: 1 wood 2 metal 3 cloth 4 stone 5 leaves 6 hide 7 army paint 8 trim paint 9 army cloth
def k(c,n):return c[:6]+(n,)
M=U.M
M.update(team=k(M['team'],9),steel=k(M['steel'],2),iron=k(M['iron'],2),gold=k(M['gold'],2),wood=k(M['wood'],1),dwood=k(M['dwood'],1),horse=k(M['horse'],6),canvas=k(M['canvas'],3),rope=k(M['rope'],3),stone=k(M['stone'],4),scale=(.23,.24,.26,.3,.42,0,8),belly=k(M['belly'],6),
 paint=(.8,.8,.8,.35,.36,0,7),paintd=(.8,.8,.8,.35,.45,0,8),leaf=(.17,.26,.07,0,.85,0,5),leaf2=(.10,.17,.07,0,.85,0,5),bark=(.22,.16,.11,0,.9,0,1),glow=M['fire'],skin=(.8,.8,.8,.35,.34,0,7),skin2=(.95,.72,.34,1,.32,0,2),shade=(.95,.72,.34,1,.34,0,2),nose=(.1,.1,.1,0,.5,0,0),eye=M['fire'],armor=(.70,.73,.78,.9,.32,0,2),
 base=k(M['wood'],1),cloth=(.8,.8,.8,.35,.34,0,7),horn=k(M['gold'],2),teeth=(.9,.9,.85,0,.4,0,0),face=(.72,.52,.40,0,.7,0,0))
def wheels(s,r=.40,y=.12,w=.12,n=4,zz=(.26,-.26)):
    s.layer('wh')
    for z in zz:
        for x in(r,-r):
            s.add(5,(x,y,z),[.0],rot=(0,0,90),poly=[(0,-.045),(w,-.045),(w,.045),(0,.045)],m='wood',br=.3)
            s.tor((x,y,z),w,.018,rot=(0,0,90),m='iron',k=0);s.ell((x*1.1,y,z),(.03,.035,.035),m='iron',k=0)
    s.layer('ax')
    for z in zz:s.cone((-r,y,z),(r,y,z),.028,.028,m='iron',k=0)
def deck(s,r=.42,y=.24,h=.035):
    s.layer('deck');n=7
    for i in range(n):
        x=(i-(n-1)/2)*(2*r/n);l=math.sqrt(max(.01,r*r*1.25-x*x));s.box((x,y,0),(r/n-.006,h,min(l,r*1.02)),.006,m='wood',k=0)
    s.layer('frame')
    for z in(-r*.98,r*.98):s.box((0,y-.005,z),(r*.80,h*1.25,.03),.008,m='dwood',k=0)
    for x in(-r*.98,r*.98):s.box((x,y-.005,0),(.03,h*1.25,r*.80),.008,m='dwood',k=0)
def prof(pts,n=22):
    from scipy.interpolate import PchipInterpolator as PI
    P=np.array(pts);t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];u=np.linspace(0,t[-1],n);return [(float(a),float(b)) for a,b in zip(PI(t,P[:,0])(u),PI(t,P[:,1])(u))]
def lath(s,l,pts,m='paint',dy=0,n=22,r=.008):
    q=prof(pts,n);s.layer(l);s.lathe((0,dy,0),[(0,q[0][1])]+q+[(0,q[-1][1])],r=r,m=m)
def band(s,y,R,r=.022,m='gold'):s.layer('bd%g'%y);s.tor((0,y,0),R,r,m=m)
def rivets(s,y,R,n,r=.016,m='gold'):
    s.layer('rv%g'%y)
    for i in range(n):
        a=i*2*math.pi/n;s.ell((math.sin(a)*R,y,math.cos(a)*R),(r,r,r),m=m,k=0)
def drape(s,y,R,n,w=.075,h=.30,m='team',phase=0):
    s.layer('dr%g'%y)
    for i in range(n):
        a=360*i/n+phase
        with s.at((0,0,0),rot=(0,a,0)):s.ext((0,y,R),[(-w,h/2),(w,h/2),(w,-h*.35),(0,-h*.5),(-w,-h*.35)],.012,m=m,k=0)
def pawnT():
    s=N();s.layer('pole')
    for x in(-.30,.30):s.cone((x,.17,-.74),(x,.17,.74),.032,.032,m='dwood',k=0)
    for z in(-.30,0,.30):s.cone((-.34,.19,z),(.34,.19,z),.03,.03,m='dwood',k=0)
    deck(s,.34,.235,.03)
    lath(s,'b',[(.36,.27),(.375,.33),(.33,.40),(.23,.47),(.17,.60),(.145,.78),(.18,.93)]);band(s,.345,.375,.024);band(s,.94,.205,.034);rivets(s,.40,.335,12);s.layer('ball');s.ell((0,1.17,0),(.255,.255,.255),m='paint');s.layer('bs');s.tor((0,1.17,0),.257,.013,m='gold');s.tor((0,1.17,0),.257,.013,rot=(90,0,0),m='gold',k=0);s.ell((0,1.43,0),(.045,.06,.045),m='gold',k=0);s.layer('pike')
    for q in(-1,1):s.cone((q*.16,.44,.16),(q*.50,.50,.50),.022,.022,m='wood',k=0);s.cone((q*.49,.50,.49),(q*.62,.52,.62),.050,.006,m='steel',k=0)
    return s
def knightT():
    s=N();wheels(s,.40,.13,.13);deck(s,.38,.27,.03);lath(s,'b',[(.36,.30),(.375,.36),(.34,.42),(.30,.48),(.31,.55)]);band(s,.37,.375,.024);band(s,.55,.33,.03);rivets(s,.44,.335,12);s.bone='root'
    with s.at((0,1.44,-.10),2.05):bz.head_horse(s,False,False)
    s.piv={'root':(0,0,0)};return s
def bishopB():
    s=N();s.layer('env');Y=1.28;q=prof([(.03,Y-.62),(.19,Y-.50),(.36,Y-.27),(.445,Y-.02),(.40,Y+.22),(.25,Y+.50),(.11,Y+.70),(.03,Y+.80)],26);s.lathe((0,0,0),[(0,q[0][1])]+q+[(0,q[-1][1])],r=.01,m='team')
    s.box((.25,Y+.36,0),(.34,.060,.6),.006,rot=(0,0,54),m='glow',op=1,k=.004);s.layer('in');s.ell((0,Y+.18,0),(.31,.33,.31),m='glow')
    s.layer('gore')
    for i in range(10):
        a=i*math.pi/5+.31;d=(math.sin(a),math.cos(a));s.bez((d[0]*.15,Y-.50,d[1]*.15),(d[0]*.68,Y-.05,d[1]*.68),(d[0]*.24,Y+.53,d[1]*.24),.011,.011,m='rope',k=0)
    s.layer('g');s.tor((0,Y-.10,0),.442,.030,m='gold');s.tor((0,Y+.52,0),.240,.022,m='gold',k=0);s.ell((0,Y+.84,0),(.075,.09,.075),m='gold',k=0)
    s.layer('bask');s.lathe((0,.34,0),[(0,0),(.15,0),(.19,.20),(.165,.20),(.13,.03),(0,.03)],r=.008,m='dwood');s.tor((0,.545,0),.18,.022,m='gold',k=0);s.layer('crew')
    for a in(.6,2.7,4.8):s.ell((math.sin(a)*.09,.60,math.cos(a)*.09),(.045,.09,.045),m='steel',k=0)
    s.layer('fl');s.ell((0,.70,0),(.035,.07,.035),m='fire');s.layer('rp')
    for i in range(6):
        a=i*math.pi/3;s.cone((math.sin(a)*.17,.54,math.cos(a)*.17),(math.sin(a)*.20,Y-.40,math.cos(a)*.20),.010,.010,m='rope',k=0)
    # four crews hold it along the diagonals, the way it strikes
    for i in range(4):
        a=math.pi/4+i*math.pi/2;d=(math.sin(a),math.cos(a));s.layer('tie');s.cone((d[0]*.16,.46,d[1]*.16),(d[0]*.70,.10,d[1]*.70),.012,.012,m='rope',k=0)
        with s.at((d[0]*.70,0,d[1]*.70),rot=(0,45+i*90,0)):
            s.layer('bal');s.box((0,.05,0),(.05,.035,.12),.01,m='dwood',k=0);s.cone((0,.13,-.10),(0,.13,.17),.022,.018,m='wood',k=0);s.bez((-.13,.13,.06),(0,.13,.17),(.13,.13,.06),.017,.017,m='iron',k=0);s.cone((0,.05,0),(0,.13,0),.025,.025,m='iron',k=0);s.cone((0,.15,.10),(0,.15,.28),.012,.004,m='steel',k=0)
    s.layer('pen')
    for i in range(4):
        with s.at((0,0,0),rot=(0,45+i*90,0)):
            A=(.36,.92);B=(1.04,.08);L=math.hypot(B[0]-A[0],B[1]-A[1])/2;s.box((0,(A[1]+B[1])/2,(A[0]+B[0])/2),(.040,.010,L),.004,rot=(math.degrees(math.atan2(A[1]-B[1],B[0]-A[0])),0,0),m='team',k=0);s.cone((0,.0,B[0]),(0,.26,B[0]),.020,.016,m='gold',k=0)
    return s
def rookT():
    s=N();wheels(s,.46,.14,.14,zz=(.30,0,-.30));s.layer('sk');s.lathe((0,0,0),[(0,.20),(.50,.20),(.50,.34),(.44,.40),(0,.40)],r=.01,m='iron');rivets(s,.27,.505,16,.018,'gold')
    s.layer('st')
    for i in range(18):
        a=i*2*math.pi/18;x,z=math.sin(a),math.cos(a);s.cone((x*.375,.38,z*.375),(x*.315,1.10,z*.315),.068,.058,m='paint',k=.008)
    s.lathe((0,0,0),[(0,.38),(.36,.38),(.31,1.12),(0,1.12)],m='paint',k=.01);band(s,.56,.415,.022,'iron');band(s,.86,.385,.022,'iron');band(s,1.10,.375,.034,'gold')
    s.layer('top');s.lathe((0,0,0),[(0,1.11),(.38,1.11),(.45,1.20),(.45,1.32),(.36,1.32),(.36,1.24),(0,1.24)],r=.01,m='paint');s.cren((0,1.40,0),.405,.052,.13,8,.062,-.06,m='paint',k=0);s.layer('tg');s.tor((0,1.20,0),.462,.02,m='gold')
    s.layer('fl');s.lathe((0,1.235,0),[(0,0),(.35,0),(.35,.016),(0,.016)],m='wood');s.layer('br');s.lathe((0,1.24,0),[(0,0),(.09,0),(.14,.10),(.11,.10),(0,.05)],r=.008,m='iron');s.ell((0,1.36,0),(.095,.08,.095),m='fire')
    s.layer('can')
    for a in(0,90,180,270):
        q=math.radians(a);d=(math.sin(q),math.cos(q));s.cone((d[0]*.25,.72,d[1]*.25),(d[0]*.68,.72,d[1]*.68),.088,.068,m='iron',k=0);s.tor((d[0]*.66,.72,d[1]*.66),.07,.022,rot=(90,a,0),m='gold',k=0);s.box((d[0]*.38,.72,d[1]*.38),(.12,.12,.12),.015,rot=(0,a,0),m='dwood',k=0)
    drape(s,.92,.392,4,.09,.34,'team',45);s.layer('win')
    for a in(45,135,225,315):
        q=math.radians(a+22);s.box((math.sin(q)*.385,.52,math.cos(q)*.385),(.022,.045,.022),.004,rot=(0,a+22,0),m='fire',k=0)
    return s
def queenT():
    s=N();s.layer('star')
    for i in range(8):
        a=i*45;L=.70 if i%2==0 else .66
        with s.at((0,0,0),rot=(0,a,0)):s.cone((0,.16,.30),(0,.13,L),.055,.012,m='gold',k=0);s.box((0,.14,.40),(.045,.05,.10),.01,m='dwood',k=0)
    s.layer('bs');s.lathe((0,0,0),[(0,.05),(.44,.05),(.46,.16),(.40,.26),(0,.26)],r=.012,m='dwood');rivets(s,.13,.465,16,.018);lath(s,'b',[(.37,.25),(.385,.32),(.32,.42),(.22,.55),(.165,.80),(.145,1.12),(.18,1.32)]);band(s,.32,.385,.024);band(s,1.33,.235,.036)
    s.layer('rib')
    for i in range(8):
        a=i*math.pi/4;d=(math.sin(a),math.cos(a));s.bez((d[0]*.33,.41,d[1]*.33),(d[0]*.15,.60,d[1]*.15),(d[0]*.155,1.20,d[1]*.155),.016,.011,m='gold',k=0)
    lath(s,'cup',[(.15,1.38),(.18,1.50),(.27,1.72),(.31,1.80),(.25,1.82),(.1,1.74)]);s.layer('cr');s.tor((0,1.66,0),.255,.02,m='gold')
    s.layer('pt')
    for i in range(8):
        a=(i+.5)*math.pi/4;d=(math.sin(a),math.cos(a));s.cone((d[0]*.265,1.76,d[1]*.265),(d[0]*.36,2.00,d[1]*.36),.056,.026,m='gold',k=.02);s.ell((d[0]*.365,2.04,d[1]*.365),(.05,.05,.05),m='gold',k=0)
    s.layer('orb');s.ell((0,1.90,0),(.15,.15,.15),m='fire');s.layer('oc')
    for a in(0,90):s.tor((0,1.90,0),.155,.012,rot=(90,a,0),m='gold',k=0)
    drape(s,.66,.235,4,.06,.36,'team',0);return s
def kingT():
    s=N();s.layer('pl');s.lathe((0,0,0),[(0,.04),(.60,.04),(.62,.11),(.58,.16),(0,.16)],r=.01,m='dwood');s.layer('gl');s.tor((0,.11,0),.605,.022,m='gold')
    s.layer('t');s.lathe((0,0,0),[(0,.15),(.46,.15),(.44,.42),(0,.42)],r=.01,m='canvas');s.layer('strip')
    for i in range(12):
        a=i*math.pi/6;s.box((math.sin(a)*.447,.28,math.cos(a)*.447),(.05,.13,.016),.004,rot=(-4,math.degrees(a),0),m='team',k=0)
    s.layer('ro');q=prof([(.54,.40),(.55,.46),(.38,.58),(.26,.72)],12);s.lathe((0,0,0),[(0,.40)]+q+[(0,.72)],r=.01,m='team');s.layer('rb')
    for i in range(12):
        a=i*math.pi/6+.26;d=(math.sin(a),math.cos(a));s.bez((d[0]*.555,.455,d[1]*.555),(d[0]*.37,.57,d[1]*.37),(d[0]*.26,.73,d[1]*.26),.016,.012,m='gold',k=0);s.ell((d[0]*.555,.40,d[1]*.555),(.028,.045,.028),m='gold',k=0)
    lath(s,'b',[(.26,.70),(.20,.86),(.17,1.10),(.165,1.30),(.21,1.46)]);band(s,.74,.262,.026);band(s,1.47,.27,.040);lath(s,'cup',[(.17,1.52),(.20,1.64),(.29,1.90),(.30,1.96),(.22,2.03),(.10,2.10)]);band(s,1.94,.305,.028);rivets(s,1.86,.285,10,.022,'fire')
    s.layer('rib')
    for i in range(6):
        a=i*math.pi/3;d=(math.sin(a),math.cos(a));s.bez((d[0]*.25,.78,d[1]*.25),(d[0]*.165,.95,d[1]*.165),(d[0]*.18,1.38,d[1]*.18),.014,.011,m='gold',k=0)
    s.layer('cross');s.ell((0,2.12,0),(.08,.07,.08),m='gold')
    for z in(0,90,180,270):s.ext((0,2.40,0),[(-.04,0),(-.105,.255),(.105,.255),(.04,0)],.055,bev=.014,rot=(0,0,z),m='gold',k=.012)
    s.layer('gm');s.ell((0,2.40,0),(.055,.055,.085),m='fire');s.layer('to')
    for a in(45,135,225,315):
        q=math.radians(a);x,z=math.sin(q)*.56,math.cos(q)*.56;s.cone((x,.14,z),(x,.40,z),.017,.02,m='iron',k=0);s.ell((x,.46,z),(.036,.065,.036),m='fire',k=0)
    return s
def oak():
    s=N();s.layer('tr');s.cone((0,0,0),(.02,.35,0),.055,.035,m='bark');s.layer('lf',4,.16,9);r=np.random.default_rng(3)
    for i in range(13):
        a=r.uniform(0,6.28);d=r.uniform(.05,.27);y=r.uniform(.38,.72);q=r.uniform(.11,.19);s.ell((math.cos(a)*d,y,math.sin(a)*d),(q,q*.85,q),m='leaf' if i%3 else 'leaf2',k=.03)
    return s
def pine():
    s=N();s.layer('tr');s.cone((0,0,0),(0,.4,0),.045,.03,m='bark');s.layer('lf',4,.13,13)
    for i in range(7):
        y=.20+i*.135;R=.30*(1-i/7.6);s.lathe((0,y,0),[(0,-.02),(R,-.05),(R*.45,.09),(0,.19)],r=.012,m='leaf2',k=.02)
    return s
def tent():
    s=N();s.layer('t',4,.02,8);s.ext((0,.21,0),[(-.30,-.21),(.30,-.21),(.03,.23),(-.03,.23)],.36,bev=.02,m='canvas');s.layer('d');s.ext((0,.16,.35),[(-.09,-.17),(.09,-.17),(0,.20)],.03,m='dark');s.layer('b');s.ext((0,.215,0),[(-.31,-.21),(.31,-.21),(.035,.24),(-.035,.24)],.07,bev=.01,m='team');s.layer('p');s.cone((0,.0,.38),(0,.52,.38),.014,.012,m='wood');s.cone((0,.0,-.38),(0,.52,-.38),.014,.012,m='wood');return s
UN2=[u for u in U.UN if u[0] in('soldier','rider','dragon','treb','castle')]+[('pawnT',pawnT,2600,.0085,(-.66,-.02,-.80,.66,1.52,.80)),('knightT',knightT,6500,.0085,(-.60,-.02,-.62,.60,2.05,.66)),('bishopB',bishopB,7600,.0085,(-.85,-.02,-.85,.85,2.24,.85)),('rookT',rookT,6500,.0085,(-.76,-.02,-.76,.76,1.58,.76)),('queenT',queenT,6500,.0085,(-.76,-.02,-.76,.76,2.14,.76)),('kingT',kingT,7500,.0085,(-.68,-.02,-.68,.68,2.72,.68)),('oak',oak,420,.012,(-.55,-.02,-.55,.55,1.0,.55)),('pine',pine,360,.012,(-.42,-.02,-.42,.42,1.3,.42)),('tent',tent,260,.012,(-.38,-.02,-.44,.38,.58,.44))]
if __name__=='__main__':
    from PIL import Image
    ims=[]
    for n,f,T,h,b in UN2[5:]:
        s=f();s.pack();o=np.zeros((560,420,3),np.uint8);hh=1.3 if n[-1] in'TB' else .62;cam=np.array([.6,1.08 if n[-1] in'TB' else .42,3,hh],np.float32);lib.render(o.ctypes.data_as(C.c_void_p),420,560,fp(cam),fp(s.MA),len(BN));ims.append(o)
    o=Image.new('RGB',(2100,1120))
    for i,m in enumerate(ims):o.paste(Image.fromarray(m),((i%5)*420,(i//5)*560))
    o.save('sheet.png')
