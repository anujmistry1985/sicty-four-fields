# A harder country: a fortress behind the enemy, a ruined chapel, a gibbet at the crossroads, and a brazier by the king's seat.
from units7 import *
def drum(s,x,z,r,h,merl=8,roof=0):
    s.cone((x,0,z),(x,h,z),r*1.10,r*.94,m='stone',k=0) if False else None
    with s.at((x,0,z)):
        s.lathe((0,0,0),[(0,0),(r*1.18,0),(r*1.02,h*.22),(r*.92,h*.82),(r*1.14,h*.90),(r*1.14,h),(r*.94,h),(r*.94,h*.95),(0,h*.95)],r=.006,m='stone',k=0)
        if roof:s.lathe((0,h*.95,0),[(0,0),(r*1.05,0),(r*.60,roof*.45),(r*.10,roof),(0,roof*1.02)],r=.004,m='dark',k=0)
        else:
            for i in range(merl):a=i/merl*6.28318;s.box((math.sin(a)*r*1.05,h+.022,math.cos(a)*r*1.05),(r*.20,.030,r*.14),.003,rot=(0,math.degrees(a),0),m='stone',k=0)
def castle():
    s=N();s.layer('crag',4,.045,5);s.ell((0,-.10,-.06),(1.12,.34,.86),m='stone',k=0);s.ell((.42,-.02,-.30),(.52,.34,.42),m='stone',k=.12);s.layer('wall',4,.008,16)
    P=[(-.78,.40),(-.20,.58),(.30,.56),(.80,.28),(.72,-.42),(-.10,-.60),(-.76,-.34)]
    for (x0,z0),(x1,z1) in zip(P,P[1:]+P[:1]):
        cx,cz=(x0+x1)/2,(z0+z1)/2;L=math.hypot(x1-x0,z1-z0);a=math.degrees(math.atan2(-(z1-z0),x1-x0));s.box((cx,.27,cz),(L/2,.19,.045),.006,rot=(0,a,0),m='stone',k=0)
        n=int(L/.085)
        for i in range(n):t=(i+.5)/n;s.box((x0+(x1-x0)*t,.478,z0+(z1-z0)*t),(.022,.026,.045),.003,rot=(0,a,0),m='stone',k=0)
    s.layer('tow',4,.008,16)
    for (x,z),h in zip(P,(.74,.70,.70,.80,.72,.66,.90)):drum(s,x,z,.105,h)
    # the gate between two drums
    s.layer('gate');s.box((.05,.33,.62),(.17,.25,.10),.008,m='stone',k=0);s.layer('door');s.ext((.05,.22,.715),[(-.07,-.16),(.07,-.16),(.07,.06),(0,.13),(-.07,.06)],.012,m='dark',k=0)
    # the keep: one black blade of a tower, leaning on its broken sister
    s.layer('keep',4,.010,14);s.ext((.16,1.02,-.16),[(-.21,-.88),(.21,-.88),(.165,.72),(.20,.80),(.20,.92),(-.20,.92),(-.20,.80),(-.165,.72)],.19,m='stone',k=0);s.ext((-.20,.68,-.20),[(-.15,-.60),(.15,-.60),(.13,.34),(.05,.22),(-.02,.48),(-.13,.40)],.14,m='stone',k=0);s.layer('spire')
    for x,z,h in((.02,-.02,.52),(.30,-.02,.30),(.02,-.30,.30),(.30,-.30,.74)):s.cone((x,1.90,z),(x,1.94+h,z),.050,.004,m='stone',k=0)
    s.layer('hall');s.box((-.34,.38,.14),(.20,.22,.14),.008,m='stone',k=0);s.ext((-.34,.66,.14),[(-.23,-.06),(.23,-.06),(0,.16)],.15,m='dark',k=0)
    s.layer('win')
    for x,y,z in((.08,.80,.035),(.24,1.02,.035),(.10,1.28,.030),(.22,1.52,.026),(.16,1.70,.022),(-.22,.66,-.055),(-.44,.42,.285),(-.34,.42,.285),(-.24,.42,.285),(-.03,.44,.722),(.13,.44,.722)):s.box((x,y,z),(.014,.030,.010),.002,m='fire',k=0)
    s.layer('flag')
    for x,y,z in((.05,.64,.735),):s.box((x,y-.12,z),(.055,.16,.006),.002,m='team',k=0)
    s.box((.16,1.34,.040),(.075,.30,.006),.002,m='team',k=0);return s
def ruin():
    """A roofless chapel, half of it fallen."""
    s=N();s.layer('b',4,.014,9);s.box((0,.03,0),(.62,.04,.44),.012,m='stone',k=0);s.layer('w',4,.016,8)
    s.ext((-.52,.42,0),[(-.36,-.40),(.36,-.40),(.36,.26),(.10,.50),(0,.72),(-.14,.46),(-.36,.20)],.045,rot=(0,90,0),m='stone',k=0)
    s.ext((-.02,.30,-.34),[(-.50,-.28),(.50,-.28),(.46,-.02),(.24,.05),(.10,.34),(-.12,.28),(-.22,.44),(-.50,.40)],.045,m='stone',k=0);s.ext((-.14,.24,.34),[(-.38,-.22),(.30,-.22),(.22,.02),(.02,-.04),(-.10,.30),(-.38,.44)],.045,m='stone',k=0)
    for x in(-.34,.02):s.ext((x,.30,-.34),[(-.055,-.20),(.055,-.20),(.055,.08),(0,.18),(-.055,.08)],.12,m='stone',op=1,k=0)
    s.ext((-.52,.50,0),[(-.10,-.26),(.10,-.26),(.10,.08),(0,.26),(-.10,.08)],.12,rot=(0,90,0),m='stone',op=1,k=0);s.layer('f',4,.012,11);r=np.random.default_rng(5)
    for i in range(12):s.box((r.uniform(.05,.72),.08,r.uniform(-.46,.50)),(r.uniform(.03,.08),r.uniform(.03,.06),r.uniform(.03,.07)),.01,rot=(r.uniform(-20,20),r.uniform(0,90),r.uniform(-20,20)),m='stone',k=0)
    for z in(-.14,.14):s.cone((.28,.05,z),(.28,.30+.2*(z>0),z),.05,.045,m='stone',k=0)
    return s
def brazier():
    s=N();s.layer('b');s.lathe((0,.62,0),[(0,0),(.10,0),(.21,.14),(.235,.15),(.195,.17),(.09,.05),(0,.05)],r=.006,m='metal' if 'metal' in s.ma else 'dwood',k=0) if hasattr(s,'ma') else s.lathe((0,.62,0),[(0,0),(.10,0),(.21,.14),(.235,.15),(.195,.17),(.09,.05),(0,.05)],r=.006,m='steel',k=0);s.layer('l')
    for i in range(3):a=i/3*6.28318+.5;s.cone((math.sin(a)*.10,.66,math.cos(a)*.10),(math.sin(a)*.24,0,math.cos(a)*.24),.020,.022,m='steel',k=0)
    s.tor((0,.30,0),.155,.014,m='steel',k=0);s.layer('c')
    for i in range(7):a=i*2.4;s.ell((math.sin(a)*.10*(i>0),.78+.02*(i%2),math.cos(a)*.10*(i>0)),(.06,.045,.05),m='dark',k=0)
    return s
UN8=[u for u in UN7 if u[0] not in('shrine','buffalo')]+[('castle',castle,10000,.0095,(-1.20,-.30,-1.0,1.20,2.78,.90)),('ruin',ruin,1500,.010,(-.78,-.02,-.56,.84,1.24,.60)),('brazier',brazier,900,.007,(-.32,-.02,-.32,.32,.90,.32))]
if __name__=='__main__':
    from PIL import Image
    o=Image.new('RGB',(2000,640))
    for i,(f,y,h) in enumerate(((castle,.35,1.75),(castle,2.6,1.75),(ruin,.6,1.0),(ruin,3.7,1.0),(brazier,.4,.7))):
        s=f();s.pack();a=np.zeros((640,400,3),np.uint8);cam=np.array([y,.45,3,h],np.float32);lib.render(a.ctypes.data_as(C.c_void_p),400,640,fp(cam),fp(s.MA),len(BN));o.paste(Image.fromarray(a),(i*400,0))
    o.save('/tmp/fig.png')
