# Each force is one plain, unmistakable thing: a balloon, a tower, a dragon, a king. (The soldier and the horseman are the modelled men.)
from units2 import *
import beasts as bz
def balloonM():
    s=N();Y=1.36;s.layer('env');q=prof([(.10,Y-.60),(.20,Y-.50),(.42,Y-.26),(.54,Y+.04),(.50,Y+.28),(.34,Y+.47),(.12,Y+.57),(.0,Y+.585)],26);s.lathe((0,0,0),[(0,q[0][1])]+q+[(0,q[-1][1])],r=.01,m='team')
    s.layer('g');s.tor((0,Y+.0,0),.548,.022,m='gold');s.tor((0,Y-.58,0),.125,.022,m='gold',k=0);s.ell((0,Y+.60,0),(.07,.045,.07),m='gold',k=0);s.layer('gore')
    for i in range(12):
        a=i*math.pi/6;d=(math.sin(a),math.cos(a));s.bez((d[0]*.20,Y-.50,d[1]*.20),(d[0]*.80,Y-.02,d[1]*.80),(d[0]*.10,Y+.575,d[1]*.10),.010,.010,m='rope',k=0)
    s.layer('bask');s.lathe((0,.16,0),[(0,0),(.20,0),(.245,.26),(.215,.26),(.18,.03),(0,.03)],r=.008,m='wood');s.tor((0,.42,0),.232,.026,m='dwood',k=0);s.tor((0,.28,0),.232,.014,m='rope',k=0);s.layer('rp')
    for i in range(8):
        a=i*math.pi/4+.2;s.cone((math.sin(a)*.225,.42,math.cos(a)*.225),(math.sin(a)*.36,Y-.33,math.cos(a)*.36),.011,.011,m='rope',k=0)
    s.layer('fl');s.ell((0,.66,0),(.045,.10,.045),m='fire');s.layer('crew')
    for a in(.6,2.7,4.8):s.ell((math.sin(a)*.11,.47,math.cos(a)*.11),(.05,.10,.05),m='steel',k=0)
    for i in range(6):
        a=i*math.pi/3;s.ell((math.sin(a)*.27,.24,math.cos(a)*.27),(.045,.075,.045),m='canvas',k=0)
    return s
def towerM():
    s=N();s.layer('st');s.lathe((0,0,0),[(0,0),(.50,0),(.47,.10),(.41,.20),(.37,.60),(.355,.98),(.42,1.08),(.47,1.14),(.47,1.27),(.375,1.27),(.375,1.20),(0,1.20)],r=.012,m='stone');s.layer('cr');s.cren((0,1.35,0),.425,.055,.15,8,.075,-.06,m='stone',k=0)
    s.layer('b1');s.tor((0,.20,0),.415,.030,m='stone');s.tor((0,1.10,0),.435,.026,m='stone')
    # a painted cone roof and a long flag: the side it fights for is seen from any height
    s.layer('tur');s.lathe((0,1.18,0),[(0,0),(.225,0),(.225,.26),(0,.26)],r=.008,m='stone');s.layer('roof');s.lathe((0,1.42,0),[(0,0),(.315,0),(.30,.05),(.17,.30),(.03,.62),(0,.64)],r=.008,m='team');s.tor((0,1.43,0),.312,.016,m='gold',k=0);s.ell((0,2.08,0),(.035,.05,.035),m='gold',k=0)
    drape(s,.80,.392,4,.135,.52,'team',0);s.layer('win')
    for a in(45,135,225,315):
        q=math.radians(a);s.box((math.sin(q)*.375,.62,math.cos(q)*.375),(.035,.075,.03),.012,rot=(0,a,0),m='fire',k=0)
    s.layer('do');s.ext((0,.17,.455),[(-.10,-.17),(.10,-.17),(.10,.08),(0,.17),(-.10,.08)],.03,m='dwood')
    return s
def dragonM():
    s=U.dragon();s.layer('crw')
    for i in range(7):
        a=i*2*math.pi/7;s.cone((math.sin(a)*.055,.665,.735+math.cos(a)*.055),(math.sin(a)*.085,.775,.735+math.cos(a)*.085),.016,.005,m='gold',k=0)
    s.tor((0,.665,.735),.056,.014,m='gold',k=0);return s
def kingM():
    s=N();s.layer('dais');s.lathe((0,0,0),[(0,0),(.50,0),(.50,.07),(.42,.07),(.42,.14),(0,.14)],r=.012,m='stone');s.tor((0,.075,0),.50,.014,m='gold',k=0)
    s.layer('robe',3,.03,13);s.lathe((0,0,0),[(0,.14),(.36,.14),(.35,.24),(.29,.45),(.235,.75),(.215,.95),(0,.95)],r=.012,m='canvas',k=.03);s.layer('tab');s.ext((0,.52,.33),[(-.13,-.36),(.13,-.36),(.10,.42),(-.10,.42)],.03,rot=(-14,0,0),m='team')
    s.layer('tor');s.ell((0,1.18,0),(.26,.27,.19),m='team',k=.05);s.tor((0,.95,0),.225,.030,m='gold',k=0)
    # the cloak: wide, in the colour of his side, spread behind him
    s.layer('cape',3,.03,11);s.lathe((0,0,-.04),[(.22,1.40),(.33,1.18),(.40,.85),(.50,.45),(.60,.16),(.565,.16),(.465,.45),(.365,.85),(.295,1.18),(.18,1.40)],r=.008,m='team',k=.02);s.box((0,.8,.50),(.75,.95,.42),m='team',op=1,k=.03)
    s.layer('erm');s.tor((0,1.40,-.01),.20,.085,m='canvas');s.layer('ermb');s.lathe((0,0,-.04),[(.575,.15),(.625,.15),(.625,.23),(.575,.23)],r=.02,m='canvas',k=0);s.box((0,.2,.50),(.8,.3,.42),m='canvas',op=1,k=.02)
    s.layer('arm');
    for q in(-1,1):s.cone((q*.27,1.32,.02),(q*.40,1.08,.16),.095,.085,m='team',k=.02);s.cone((q*.40,1.08,.16),(q*.07,1.03,.42),.085,.06,m='team',k=.02);s.ell((q*.05,1.03,.43),(.06,.055,.055),m='face',k=0)
    s.layer('sw');s.box((0,.56,.44),(.052,.42,.014),.006,m='steel');s.cone((0,.98,.44),(0,1.17,.44),.022,.022,m='dwood',k=0);s.cone((-.17,.985,.44),(.17,.985,.44),.028,.028,m='gold',k=0);s.ell((0,1.20,.44),(.042,.042,.042),m='gold',k=0)
    s.layer('hd');s.cone((0,1.40,0),(0,1.54,.01),.085,.08,m='face');s.ell((0,1.66,.02),(.150,.175,.160),m='face',k=.03);s.ell((0,1.645,.175),(.028,.035,.035),m='face',k=.02);s.layer('bd');s.ell((0,1.55,.10),(.125,.135,.095),m='canvas',k=.04);s.ell((0,1.66,-.05),(.170,.165,.150),m='canvas',k=.04);s.layer('ey')
    for q in(-1,1):s.ell((q*.055,1.69,.168),(.020,.018,.014),m='dark',k=0)
    s.layer('cw');s.lathe((0,1.775,-.005),[(.150,-.03),(.180,-.03),(.190,.06),(.160,.06)],r=.008,m='gold');s.ell((0,1.80,-.005),(.150,.085,.150),m='team',k=0)
    for i in range(8):
        a=i*math.pi/4;R=.172;s.cone((math.sin(a)*R,1.81,math.cos(a)*R),(math.sin(a)*.218,1.99,math.cos(a)*.218),.036,.012,m='gold',k=0);s.ell((math.sin(a)*.220,2.00,math.cos(a)*.220),(.026,.026,.026),m='gold',k=0)
    return s
UN3=[('balloon',balloonM,7000,.0085,(-.66,.10,-.66,.66,2.08,.66)),('towerM',towerM,6500,.0085,(-.60,-.02,-.60,.60,2.18,.60)),('dragon',dragonM,9000,.0085,(-1.16,-.02,-1.02,1.16,.98,1.06)),('kingM',kingM,7500,.0085,(-.68,-.02,-.70,.68,2.08,.62))]
