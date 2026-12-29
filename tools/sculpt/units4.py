# The living diorama: a war elephant, a king who walks, and the country they fight in.
from units3 import *
def elephant():
    s=N();s.layer('body',4,.010,9,);sk='ele'
    s.ell((0,.76,-.10),(.335,.325,.47),m=sk,k=.10);s.ell((0,.86,.16),(.28,.27,.30),m=sk,k=.10)
    for q in(-1,1):
        for z,b in((.22,0),(-.36,0)):s.cone((q*.185,.62,z),(q*.20,.10,z+.01),.140,.118,m=sk,k=.06);s.cone((q*.20,.10,z+.01),(q*.20,.035,z+.02),.128,.135,m=sk,k=.03)
    s.bez((0,.90,-.54),(0,.72,-.66),(.03,.42,-.62),.035,.018,m=sk,k=.02);s.ell((.03,.38,-.62),(.03,.06,.03),m='dark',k=0)
    s.layer('head',4,.008,10);s.ell((0,1.00,.50),(.215,.235,.215),m=sk,k=.05);s.ell((0,1.13,.45),(.15,.12,.14),m=sk,k=.06);s.ell((0,.88,.62),(.125,.15,.13),m=sk,k=.06)
    s.bez((0,.88,.68),(0,.62,.92),(0,.34,.80),.105,.062,m=sk,k=.05);s.bez((0,.34,.80),(0,.16,.74),(0,.13,.94),.062,.040,m=sk,k=.03)
    s.layer('ears',4,.006,12)
    for q in(-1,1):
        with s.at((q*.19,1.02,.40),rot=(0,q*28,q*-8)):s.ell((q*.17,-.03,0),(.205,.255,.026),m=sk,k=.02);s.ell((q*.13,-.19,0),(.12,.14,.024),m=sk,k=.04)
    s.layer('tusk')
    for q in(-1,1):s.bez((q*.105,.82,.66),(q*.17,.60,.84),(q*.15,.66,1.06),.042,.012,m='teeth',k=0);s.tor((q*.112,.795,.685),.046,.012,rot=(40,0,0),m='gold',k=0)
    s.layer('eye')
    for q in(-1,1):s.ell((q*.178,1.02,.625),(.022,.026,.022),m='dark',k=0)
    # caparison in the colour of his side, hemmed with gold
    s.layer('hem');s.ell((0,.78,-.10),(.385,.372,.44),m='gold',k=0);s.box((0,.20,-.1),(.6,.33,.8),m='gold',op=1,k=0)
    s.layer('cap');s.ell((0,.785,-.10),(.395,.380,.430),m='team',k=0);s.box((0,.24,-.1),(.6,.335,.8),m='team',op=1,k=0)
    s.layer('brow');s.ext((0,1.13,.62),[(-.13,.10),(.13,.10),(.10,-.04),(0,-.22),(-.10,-.04)],.030,rot=(-22,0,0),m='team',k=0);s.ell((0,1.10,.690),(.032,.032,.02),m='gold',k=0)
    # the tower he carries
    s.layer('sad');s.box((0,1.125,-.12),(.25,.035,.25),.02,m='dwood',k=0);s.layer('tw');s.lathe((0,1.12,-.12),[(0,0),(.255,0),(.235,.06),(.225,.30),(.285,.38),(.285,.46),(.225,.46),(.225,.40),(0,.40)],r=.010,m='stone')
    s.layer('cr');s.cren((0,1.63,-.12),.255,.040,.055,8,.060,-.03,m='stone',k=0);s.tor((0,1.20,-.12),.246,.018,m='gold',k=0)
    drape(s,1.31,.232,4,.075,.20,'team',0) if False else None
    s.layer('win')
    for a in(0,90,180,270):
        q=math.radians(a);s.box((math.sin(q)*.226,1.34,-.12+math.cos(q)*.226),(.026,.052,.018),.010,rot=(0,a,0),m='fire',k=0)
    s.layer('pole');s.cone((0,1.5,-.12),(0,2.06,-.12),.016,.012,m='dwood',k=0);s.ell((0,2.08,-.12),(.028,.03,.028),m='gold',k=0);s.layer('flag');s.ext((0,1.92,-.29),[(-.16,.11),(.16,.11),(.16,-.11),(-.05,0)],.012,rot=(0,90,0),m='team',k=0)
    return s
import inspect
_k=inspect.getsource(kingM).split('\n');exec('\n'.join(['def kingL():']+['    s=N()']+[l for l in _k[1:] if "'dais'" not in l]))
def rock(seed):
    def f():
        s=N();s.layer('r',4,.05,5);r=np.random.default_rng(seed)
        for i in range(6):a=r.uniform(0,6.28);d=r.uniform(0,.22);s.box((math.cos(a)*d,r.uniform(.05,.16),math.sin(a)*d),(r.uniform(.10,.18),r.uniform(.08,.17),r.uniform(.09,.16)),.03,rot=(r.uniform(-25,25),r.uniform(0,90),r.uniform(-25,25)),m='stone',k=.03)
        return s
    return f
def pineL():
    s=N();s.layer('tr',4,.02,9);s.cone((0,0,0),(0,.5,0),.060,.035,m='bark');s.layer('lf',4,.045,11);r=np.random.default_rng(5)
    for i in range(5):
        y=.22+i*.215;R=.36*(1-i/5.9)
        s.lathe((r.uniform(-.015,.015),y,r.uniform(-.015,.015)),[(0,.02),(R*.6,-.01),(R,-.07),(R*.72,.05),(R*.30,.20),(0,.30)],r=.018,m='leaf2' if i%2 else 'leaf',k=.012)
    return s
def oakL():
    s=N();s.layer('tr',4,.02,9);s.bez((0,0,0),(.03,.22,.01),(-.02,.48,0),.070,.040,m='bark');s.bez((0,.24,0),(.10,.34,.03),(.18,.48,.04),.032,.020,m='bark',k=.02);s.layer('lf',4,.055,10);r=np.random.default_rng(8)
    for i in range(12):
        a=i*2.4;d=.27*math.sqrt((i+.4)/12);y=.60+.24*(1-d/.3)+r.uniform(-.05,.05);q=r.uniform(.15,.20);s.ell((math.cos(a)*d,y,math.sin(a)*d),(q,q*.82,q),m='leaf' if i%3 else 'leaf2',k=.02)
    return s
def ruin():
    s=N();s.layer('w',4,.016,8);b=[(-.62,.95),(-.44,1.05),(-.27,.78),(.27,.86),(.42,.66),(.60,.40),(.76,.22)]
    s.box((-.46,.46,0),(.18,.46,.09),.012,m='stone',k=0);s.box((-.54,.98,0),(.10,.12,.09),.012,m='stone',k=0);s.box((.42,.36,0),(.15,.36,.09),.012,m='stone',k=0);s.box((.66,.17,0),(.13,.17,.09),.012,m='stone',k=0)
    for i in range(9):
        a=math.radians(180-i*22.5);s.box((-.0+math.cos(a)*.31-.0,.62+math.sin(a)*.27,0),(.062,.060,.095),.010,rot=(0,0,math.degrees(a)-90),m='stone',k=0)
    s.box((0,.98,0),(.30,.055,.08),.012,m='stone',k=0);s.box((-.20,1.08,0),(.07,.06,.08),.012,m='stone',k=0)
    s.layer('fall',4,.03,7);r=np.random.default_rng(2)
    for i in range(9):s.box((r.uniform(-.1,.95),.04,r.uniform(.12,.42)*(1 if i%2 else -1)),(r.uniform(.04,.09),.05,r.uniform(.04,.07)),.012,rot=(r.uniform(-20,20),r.uniform(0,90),r.uniform(-20,20)),m='stone',k=0)
    s.layer('ivy',4,.05,12)
    for x,y,z in((-.60,.88,.10),(-.52,.70,.11),(-.60,.50,.10),(.42,.60,.10),(.50,.44,.11),(-.1,1.03,.09)):s.ell((x,y,z),(.11,.13,.05),m='leaf',k=.02)
    return s
def pav():  # a round striped tent with a pennant
    s=N();s.layer('w',3,.012,10);s.lathe((0,0,0),[(0,0),(.36,0),(.33,.34),(0,.34)],r=.012,m='canvas');s.layer('d');s.ext((0,.14,.33),[(-.08,-.14),(.08,-.14),(.02,.17),(-.02,.17)],.05,rot=(-5,0,0),m='dark')
    s.layer('rf',3,.01,9);s.lathe((0,0,0),[(0,.33),(.42,.31),(.40,.36),(.20,.55),(.05,.76),(0,.78)],r=.010,m='team');s.tor((0,.325,0),.405,.016,m='gold',k=0);s.layer('p');s.cone((0,.74,0),(0,1.02,0),.012,.010,m='dwood',k=0);s.ell((0,1.03,0),(.022,.022,.022),m='gold',k=0);s.layer('fl');s.ext((.11,.95,0),[(-.10,.055),(.12,0),(-.10,-.055)],.008,m='team',k=0)
    return s
M.update(ele=(.44,.41,.41,0,.85,0,6),stone=(.64,.60,.53,0,.9,0,4),leaf=(.30,.43,.10,0,.85,0,5),leaf2=(.17,.32,.12,0,.85,0,5))
UN4=[('balloon',balloonM,7000,.0085,(-.66,.10,-.66,.66,2.08,.66)),('elephant',elephant,9500,.0085,(-.62,-.02,-.80,.62,2.16,1.16)),('dragon',dragonM,9000,.0085,(-1.16,-.02,-1.02,1.16,.98,1.06)),('kingM',kingL,7500,.0085,(-.68,.12,-.70,.68,2.08,.62)),
 ('pine',pineL,1300,.010,(-.46,-.02,-.46,.46,1.46,.46)),('oak',oakL,1300,.010,(-.56,-.02,-.56,.56,1.12,.56)),('rockA',rock(3),420,.012,(-.5,-.02,-.5,.5,.5,.5)),('rockB',rock(9),420,.012,(-.5,-.02,-.5,.5,.5,.5)),('ruin',ruin,2600,.010,(-.80,-.02,-.50,1.08,1.22,.50)),('pav',pav,900,.010,(-.50,-.02,-.50,.50,1.12,.50))]
if __name__=='__main__':
    from PIL import Image
    ims=[]
    for n,f,T,h,b in UN4:
        s=f();s.pack();o=np.zeros((560,420,3),np.uint8);hh=(b[4])*.62;cam=np.array([.75,.55,3,hh],np.float32);lib.render(o.ctypes.data_as(C.c_void_p),420,560,fp(cam),fp(s.MA),len(BN));ims.append(o)
    o=Image.new('RGB',(2100,1120))
    for i,m in enumerate(ims):o.paste(Image.fromarray(m),((i%5)*420,(i//5)*560))
    o.save('sheet.png')
