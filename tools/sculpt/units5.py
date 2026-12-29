# A realistic country: war elephant with a howdah, dragon, buffalo, village and shrine.
from units4 import *
M.update(ele=(.46,.40,.345,0,.9,0,6),buf=(.20,.195,.20,0,.8,0,6),thatch=(.47,.38,.25,0,.95,0,3),mudw=(.50,.42,.30,0,.95,0,4),stone=(.40,.375,.33,0,.92,0,4),tile=(.36,.17,.12,0,.85,0,4),linen=(.74,.66,.48,0,.95,0,3),wood=(.30,.205,.13,0,.85,0,1),dwood=(.17,.115,.08,0,.88,0,1),leaf=(.20,.27,.09,0,.9,0,5),leaf2=(.13,.20,.08,0,.9,0,5),scale=(.13,.15,.15,.1,.55,0,6),belly=(.34,.30,.22,0,.7,0,6))
_e=inspect.getsource(elephant).split('\n');_i=[k for k,l in enumerate(_e) if "s.layer('sad')" in l][0]
exec('\n'.join(['def eleB():']+_e[1:_i]+['    return s']))
def elephantR():
    s=eleB();s.layer('sad');s.box((0,1.125,-.12),(.27,.030,.30),.02,m='dwood',k=0)
    s.layer('rail')
    for q in(-1,1):s.box((q*.265,1.235,-.12),(.014,.085,.30),.006,m='wood',k=0);s.box((0,1.235,-.12+q*.295),(.27,.085,.014),.006,m='wood',k=0);s.box((q*.268,1.325,-.12),(.020,.014,.31),.006,m='gold',k=0);s.box((0,1.325,-.12+q*.298),(.27,.014,.020),.006,m='gold',k=0)
    s.layer('post')
    for q in(-1,1):
        for z in(-1,1):s.cone((q*.24,1.12,-.12+z*.27),(q*.24,1.72,-.12+z*.27),.016,.014,m='dwood',k=0)
    # a sweeping canopy in the colour of his side
    s.layer('can',3,.006,9);n=22
    for i in range(n):
        t=i/(n-1);w=.40*(1-t)**1.45+.012;s.box((0,1.70+.34*t,-.12),(w,.018,w*1.06),.010,m='team',k=.03)
    s.layer('trim');s.box((0,1.685,-.12),(.425,.016,.445),.010,m='gold',k=0);s.box((0,1.685,-.12),(.395,.03,.415),.004,m='gold',op=1,k=0);s.ell((0,2.08,-.12),(.032,.055,.032),m='gold',k=0)
    return s
_d=inspect.getsource(U.dragon).split('\n');exec('\n'.join(['def dragonR():']+[l.replace("m='gold',sym=True)","m='belly',sym=True)") if "layer('leg')" in l else l for l in _d[1:] if "s.layer('arm')" not in l]))
def buffalo():
    s=N();s.layer('b',4,.012,9);sk='buf';s.ell((0,.62,-.12),(.27,.27,.50),m=sk,k=.08);s.ell((0,.68,.22),(.25,.28,.26),m=sk,k=.10);s.ell((0,.58,.56),(.155,.19,.22),m=sk,k=.08);s.ell((0,.50,.80),(.115,.125,.15),m=sk,k=.05)
    for q in(-1,1):
        for z in(.22,-.42):s.cone((q*.15,.48,z),(q*.155,.22,z),.095,.055,m=sk,k=.05);s.cone((q*.155,.22,z),(q*.155,.03,z+.01),.052,.060,m=sk,k=.02)
        s.bez((q*.09,.72,.60),(q*.42,.80,.52),(q*.46,.98,.26),.055,.012,m='belly',k=0);s.ell((q*.20,.66,.60),(.09,.035,.05),m=sk,k=.02)
    s.bez((0,.70,-.60),(0,.60,-.72),(.03,.30,-.68),.026,.012,m=sk,k=.02);s.ell((.03,.26,-.68),(.028,.06,.028),m='dark',k=0);return s
def hut():
    s=N();s.layer('w',4,.010,9);s.box((0,.30,0),(.62,.30,.42),.01,m='mudw',k=0);s.box((0,.24,.425),(.13,.24,.02),.004,m='dark',k=0);s.box((.38,.34,.425),(.08,.08,.02),.004,m='dark',k=0);s.layer('p')
    for x in(-.60,-.2,.2,.60):s.cone((x,0,.50),(x,.62,.50),.022,.020,m='dwood',k=0)
    # thatch in thick courses
    for i in range(6):
        t=i/6;s.layer('t%d'%i,3,.018,16)
        for q in(-1,1):s.box((0,.60+.44*t,q*(.60-.52*t)),(.80-.03*t,.028,.105),.018,rot=(q*40,0,0),m='thatch',k=.01)
    s.layer('ri',3,.02,14);s.cone((-.78,1.075,0),(.78,1.075,0),.060,.060,m='thatch',k=0);s.layer('g',4,.01,9)
    for q in(-1,1):s.ext((q*.60,.80,0),[(-.40,-.22),(.40,-.22),(0,.24)],.02,rot=(0,90,0),m='mudw',k=0)
    return s
def stall():
    s=N();s.layer('p')
    for x in(-.44,.44):
        for z in(-.34,.34):s.cone((x,0,z),(x,.66,z),.024,.020,m='dwood',k=0)
    s.layer('r',3,.010,6);n=20
    for i in range(n):t=i/(n-1);w=.60*(1-t)+.015;s.box((0,.64+.36*t**.9,0),(w,.018,w*.82),.010,m='linen',k=.03)
    s.layer('v');s.box((0,.625,0),(.615,.035,.505),.008,m='team',k=0);s.box((0,.62,0),(.595,.06,.485),.004,m='team',op=1,k=0)
    s.layer('w');s.box((-.44,.32,0),(.014,.26,.32),.004,m='linen',k=0);s.box((0,.32,-.34),(.42,.26,.012),.004,m='linen',k=0);s.layer('t');s.box((.05,.26,.30),(.36,.018,.12),.004,m='wood',k=0);s.box((.05,.13,.30),(.34,.12,.02),.004,m='dwood',k=0);s.layer('g')
    for i in range(5):s.ell((-.18+i*.12,.31,.30),(.045,.04,.045),m='gold' if i%2 else 'mudw',k=0)
    return s
def shrine():  # a tiered stone tower on a stepped plinth
    s=N();s.layer('b',4,.012,9)
    for i,(w,y,h) in enumerate(((.66,.05,.05),(.56,.14,.045),(.46,.225,.045))):s.box((0,y,0),(w,h,w),.012,m='stone',k=0)
    s.box((0,.44,0),(.27,.20,.27),.012,m='stone',k=0);y=.64;w=.40
    for i in range(6):s.box((0,y,0),(w,.026,w),.010,m='stone',k=0);s.box((0,y+.045,0),(w*.84,.022,w*.84),.008,m='stone',k=0);s.box((0,y+.105,0),(w*.60,.055,w*.60),.008,m='stone',k=0);y+=.155-.008*i;w*=.83
    s.ell((0,y+.03,0),(.09,.075,.09),m='stone',k=.01);s.cone((0,y+.05,0),(0,y+.22,0),.035,.006,m='stone',k=0);s.layer('d')
    for a in(0,90,180,270):q=math.radians(a);s.box((math.sin(q)*.27,.42,math.cos(q)*.27),(.085,.13,.02),.02,rot=(0,a,0),m='dark',k=0)
    s.layer('of');s.ell((.18,.31,.40),(.07,.05,.05),m='gold',k=0);s.ell((-.2,.30,.42),(.05,.035,.05),m='gold',k=0);return s
def logs():
    s=N();s.layer('l',4,.010,10);r=np.random.default_rng(6)
    for row,n in enumerate((5,4,3)):
        for i in range(n):s.cone((-.36,.055+row*.092,(i-(n-1)/2)*.108),(.36+r.uniform(-.05,.05),.055+row*.092,(i-(n-1)/2)*.108),.052,.052,m='wood',k=0)
    return s
def banner():
    s=N();s.layer('p');s.cone((0,0,0),(0,1.55,0),.020,.014,m='dwood',k=0);s.cone((-.02,1.42,0),(.34,1.42,0),.012,.010,m='dwood',k=0);s.ell((0,1.57,0),(.025,.03,.025),m='gold',k=0);s.layer('f',3,.010,7);s.box((.18,.98,0),(.15,.42,.010),.004,m='team',k=0);s.layer('s');s.box((.18,1.20,0),(.152,.018,.016),.002,m='gold',k=0);s.box((.18,.70,0),(.152,.018,.016),.002,m='gold',k=0);return s
UN5=[('elephant',elephantR,10500,.0085,(-.62,-.02,-.80,.62,2.16,1.16)),('dragon',dragonR,10000,.0085,(-1.16,-.02,-1.02,1.16,.98,1.06)),('buffalo',buffalo,3600,.009,(-.56,-.02,-.80,.56,1.06,1.00)),('hut',hut,4200,.012,(-.88,-.02,-.76,.88,1.18,.76)),('stall',stall,2800,.010,(-.68,-.02,-.58,.68,1.06,.58)),('shrine',shrine,4200,.010,(-.72,-.02,-.72,.72,1.90,.72)),('logs',logs,900,.010,(-.46,-.02,-.36,.46,.36,.36)),('banner',banner,900,.009,(-.08,-.02,-.08,.40,1.64,.08)),
 ('rockA',rock(3),700,.012,(-.5,-.02,-.5,.5,.5,.5)),('rockB',rock(9),700,.012,(-.5,-.02,-.5,.5,.5,.5))]
if __name__=='__main__':
    from PIL import Image
    ims=[]
    for n,f,T,h,b in UN5:
        s=f();s.pack();o=np.zeros((560,420,3),np.uint8);hh=(b[4])*.62;cam=np.array([.75,.55,3,hh],np.float32);lib.render(o.ctypes.data_as(C.c_void_p),420,560,fp(cam),fp(s.MA),len(BN));ims.append(o)
    o=Image.new('RGB',(2100,1120))
    for i,m in enumerate(ims):o.paste(Image.fromarray(m),((i%5)*420,(i//5)*560))
    o.save('sheet.png')
