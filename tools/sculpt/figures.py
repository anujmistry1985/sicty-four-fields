# The people of both armies, sculpted without hats: each piece has its own body, stance and outline.
# A figure is a list of parts. Every part is one material and is tied to the joints in its own way.
from sculpt import *
from sculpt import _T
MATS=['skin','hair','cloth','accent','leather','steel','gold','wood','coat','mane','dark','trim']
WHITE=dict(skin=(.72,.56,.46),hair=(.46,.33,.20),cloth=(.88,.86,.82),accent=(.80,.64,.36),leather=(.58,.45,.32),steel=(.85,.86,.88),gold=(.92,.76,.42),wood=(.55,.43,.30),coat=(.86,.84,.81),mane=(.74,.70,.62),dark=(.12,.10,.09),trim=(.70,.62,.50))
def mt(P):return {k:(*P[k],.8 if k in('steel','gold') else 0,.35 if k in('steel','gold') else .85,0,0) for k in MATS}
class Fig:
    def __init__(f):f.s=S(mt(WHITE));f.G=[]
    def g(f,name,mat,tris,bind='knn',disp=0,amp=0,freq=1):f.s.layer(name,disp,amp,freq);f.G.append(dict(l=len(f.s.ly)-1,mat=mat,t=tris,b=bind));f.m=mat;return f
    def __getattr__(f,n):
        q=getattr(f.s,n)
        def w(*a,**k):
            if n not in('at',):k.setdefault('m',f.m);k.setdefault('k',0)
            return q(*a,**k)
        return w
SH,EL,WR,HA=(.20,1.45,-.02),(.352,1.205,-.05),(.505,1.068,-.195),(.565,1.04,-.285)
HJ,KN,AN,TO=(.10,.93,0),(.158,.50,-.03),(.192,.10,.005),(.205,.045,-.175)
# cloth that hangs from the shoulders: chest above, hips below
def hang(hi=1.25,lo=.75):
    def b(p):
        w=np.clip((p[:,1]-lo)/(hi-lo),0,1);return np.tile([2,0],(len(p),1)),w
    return b
def skirt(p):  # hips, a little of each thigh towards the hem
    w=1-.42*np.clip((.86-p[:,1])/.5,0,1);return np.c_[np.zeros(len(p),int),np.where(p[:,0]<0,9,16)],w
def head(f,t=150,hs=1.12,face=True):
    f.g('head','skin',t);f.cone((0,1.45,-.02),(0,1.60,-.045),.062,.056,k=.03)
    with f.at((0,1.60,-.05),sc=hs):
        f.ell((0,.095,-.005),(.080,.105,.096),k=.03);f.ell((0,.030,-.040),(.058,.060,.066),k=.03);f.cone((0,.105,-.095),(0,.065,-.120),.012,.018,k=.015)
        f.ell((.082,.075,.0),(.014,.030,.020),sym=True,k=.008);f.ell((0,.125,-.082),(.062,.016,.022),k=.02)
def crop(f,t=40,hs=1.12):  # short hair
    f.g('hair','hair',t,4)
    with f.at((0,1.60,-.05),sc=hs):f.ell((0,.128,.016),(.092,.094,.100));f.ell((0,.06,.055),(.074,.075,.055),k=.03);f.box((0,.04,-.12),(.12,.085,.055),.01,op=1,k=.02)
def long(f,t=160,hs=1.12,n=.62,w=1.):  # hair falling down the back
    f.g('hair','hair',t,lambda p:(np.tile([4,2],(len(p),1)),np.clip((p[:,1]-1.38)/.22,0,1)),1,.022,26)
    with f.at((0,1.60,-.05),sc=hs):
        f.ell((0,.128,.016),(.096,.098,.104));f.bez((0,.10,.06),(0,-.08,.14),(0,-n*.62,.155),.088*w,.045*w,k=.05);f.cone((.070,.09,.01),(.088,-.10,.04),.036,.020,sym=True,k=.03);f.box((0,.03,-.13),(.066,.092,.080),.01,op=1,k=.02)
def beard(f,t=60,hs=1.12):
    f.g('beard','hair',t,4,1,.012,30)
    with f.at((0,1.60,-.05),sc=hs):f.ell((0,.012,-.075),(.060,.070,.045));f.cone((0,-.01,-.085),(0,-.105,-.10),.046,.018,k=.03)
def hands(f,t=70,r=.040):f.g('hands','skin',t);f.ell(HA,(r,r*.85,r*1.35),rot=(20,-35,0),sym=True);f.cone(WR,HA,.032,.034,sym=True,k=.02)
def arms(f,mat,t=140,up=.062,fo=.050,wr=.036):f.g('arms',mat,t);f.ell(SH,(.088,.085,.085),sym=True);f.cone(SH,EL,up,up*.86,sym=True,k=.04);f.ell(EL,(up*.86,up*.9,up*.86),sym=True,k=.03);f.cone(EL,WR,fo,wr,sym=True,k=.03)
def legs(f,mat,t=120,th=.092,sh=.062):f.g('legs',mat,t);f.cone(HJ,KN,th,sh*1.05,sym=True,k=.03);f.cone(KN,AN,sh,.044,sym=True,k=.03);f.ell((.170,.36,.018),(.058,.12,.060),sym=True,k=.04)
def boots(f,t=90,top=.40,mat='leather'):
    q=(AN[0]+(KN[0]-AN[0])*(top-.1)/.4,top,-.005);f.g('boots',mat,t);f.cone(q,AN,.076,.056,sym=True);f.cone(AN,TO,.056,.046,sym=True,k=.03);f.ell((.192,.045,.04),(.050,.045,.055),sym=True,k=.03);f.tor(q,.066,.018,sym=True,k=.01);f.box((.2,-.1,0),(.4,.1,.5),op=1,sym=True)
def torso(f,mat,t=120,w=1.):f.g('torso',mat,t);f.ell((0,1.335,-.025),(.178*w,.185,.122*w));f.ell((0,1.12,-.01),(.142*w,.20,.105*w),k=.07);f.ell((0,.96,0),(.158*w,.12,.118*w),k=.06);f.ell((.09,1.45,-.02),(.115,.055,.070),sym=True,k=.05)
def cape(f,mat,t=200,top=1.50,bot=.10,w=.44,amp=.030,freq=9,cut=.0,z=0,bind=None,nm='cape'):
    h=top-bot;f.g(nm,mat,t,bind or hang(),3,amp,freq)
    f.lathe((0,0,z),[(.10,top),(.225,top-.07),(.285,top-.28*h),(w*.82,bot+.32*h),(w,bot),(w-.035,bot),(w*.82-.035,bot+.32*h),(.255,top-.28*h),(.195,top-.09),(.08,top-.03)],r=.008,k=.01);f.box((0,.8,-.52+cut),(.9,1.1,.50),op=1,k=.03)
def belt(f,mat='leather',y=.995,r=.160,t=36):f.g('belt',mat,t,0);f.lathe((0,y,-.004),[(r-.03,-.028),(r+.012,-.028),(r+.012,.028),(r-.03,.028)],r=.006)
def crown(f,t=170,hs=1.12,n=7,r=.108,hi=.105):
    f.g('crown','gold',t,4)
    with f.at((0,1.60,-.05),sc=hs):
        f.lathe((0,.178,.004),[(r-.018,-.022),(r+.004,-.022),(r+.012,.028),(r-.010,.028)],r=.004)
        for i in range(n):
            a=i/n*6.28318+3.14159;f.cone((math.sin(a)*(r+.004),.19,.004+math.cos(a)*(r+.004)),(math.sin(a)*(r+.034),.19+hi,.004+math.cos(a)*(r+.034)),.027,.006,k=.012)
# ---- weapons are drawn along +z from the right hand (joint 21), blade forward
def spear(f,z0=-.75,z1=1.55,t=(16,20)):f.g('shaft','wood',t[0],21);f.cone((0,0,z0),(0,0,z1-.2),.020,.018);f.g('point','steel',t[1],21);f.ext((0,0,z1-.10),[(-.055,-.07),(0,.22),(.055,-.07),(0,-.13)],.014,rot=(90,0,0))
def pose21():  # where the left forearm points when he stands, to face a shield forward
    sys.path.insert(0,'/home/claude/bl');import tt;ix,F=tt.rig('man');return F[ix['stand'][0]+4]
def shield(f,want,mk,off=.075,bone=7,c=None):
    F=pose21()[bone][:3,:3];U,_,V=np.linalg.svd(F);R=(U@V).T;n=R@np.array(want,float);n/=np.linalg.norm(n);u=R@np.array([0,1,0.]);u-=n*(u@n);u/=np.linalg.norm(u);r=np.cross(u,n);c=np.array(c if c is not None else [-.445,1.12,-.135])+n*off
    M=np.eye(4);M[:3,:3]=np.c_[r,u,n];M[:3,3]=c;t=_T(f.s,M,1)
    with t:mk(f)
# ---- the six
def pawn():
    """Infantry: bare-headed, bare-armed, a plain tunic, one round shield and a short spear."""
    f=Fig();head(f,76);crop(f,28);arms(f,'skin',76,.058,.046,.034);f.g('shins','skin',40);f.cone((.13,.68,-.02),KN,.074,.060,sym=True);f.cone(KN,AN,.056,.042,sym=True,k=.02);boots(f,44,.24)
    f.g('tunic','cloth',96,skirt2,3,.018,9);f.ell((0,1.335,-.025),(.188,.185,.130));f.ell((.10,1.45,-.02),(.120,.060,.078),sym=True,k=.05);f.cone((0,1.2,0),(0,.98,0),.150,.140,k=.06);f.lathe((0,0,0),[(0,1.0),(.150,1.0),(.225,.66),(0,.66)],r=.012,k=.05)
    belt(f,'leather',1.0,.152,24);spear(f);cape(f,'cloth',60,1.50,.78,.33,.02,9,cut=.10)
    def m(f):
        f.g('shield','cloth',34,7);f.ell((0,0,-.03),(.30,.30,.075));f.box((0,0,-.13),(.4,.4,.10),op=1);f.g('srim','trim',44,7);f.tor((0,0,-.028),.295,.024,rot=(90,0,0));f.g('boss','steel',12,7);f.ell((0,0,.045),(.085,.085,.045))
    shield(f,(-.35,.25,-.9),m);return f
def skirt2(p):
    b,w=skirt(p);hi=p[:,1]>1.02;b=b.copy();w=w.copy();q=np.clip((p[:,1]-1.0)/.25,0,1);b[hi]=[2,0];w[hi]=q[hi]
    a=np.abs(p[:,0])>.17;up=a&(p[:,1]>1.34);b[up]=np.where(p[up,0:1]<0,[[5,2]],[[12,2]]);w[up]=np.clip((np.abs(p[up,0])-.15)/.12,0,1);return b,w
def bishop():
    """Archer: tall, long-haired, a floor-length cloak in the accent colour, a bow as tall as a man."""
    f=Fig();head(f,190);long(f,170,n=.55);arms(f,'cloth',150,.060,.050,.038);hands(f,60);torso(f,'cloth',110)
    f.g('robe','cloth',190,lambda p:(np.tile([0,0],(len(p),1)),np.ones(len(p))),3,.026,8);f.lathe((0,0,0),[(0,1.05),(.150,1.05),(.185,.80),(.245,.30),(.265,.06),(0,.06)],r=.012)
    f.g('sash','accent',60,0);f.lathe((0,.98,0),[(.10,-.065),(.176,-.065),(.170,.06),(.10,.06)],r=.008)
    cape(f,'accent',260,1.52,.09,.42,.028,8,cut=.02);f.g('collar','accent',70,2);f.tor((0,1.50,-.015),.125,.048);f.ell((.15,1.475,-.01),(.10,.045,.085),sym=True,k=.05);f.g('brace','leather',50);f.cone((.40,1.155,-.10),(.50,1.07,-.19),.054,.046,sym=True)
    f.g('quiver','leather',50,2);f.cone((-.13,1.00,.27),(.13,1.50,.22),.060,.070);f.g('fletch','trim',44,2)
    for x,z in((.12,.20),(.165,.25),(.155,.18)):f.cone((x,1.52,z),(x+.045,1.68,z-.012),.026,.020)
    f.g('bow','wood',130,21);f.bez((0,.03,0),(0,.13,.45),(0,-.16,1.00),.024,.013);f.bez((0,.03,0),(0,.13,-.42),(0,-.16,-.86),.024,.013);f.cone((0,-.16,1.0),(0,-.06,1.12),.014,.010);f.cone((0,-.16,-.86),(0,-.06,-.98),.014,.010);f.g('grip','gold',20,21);f.cone((0,.035,-.09),(0,.035,.09),.032,.032);f.g('string','trim',8,21);f.cone((0,-.158,-.86),(0,-.158,1.0),.006,.006);return f
def rider():
    """Lancer: plate on the shoulders, hair streaming, a short cape and a long lance."""
    f=Fig();head(f,170);long(f,130,n=.40);arms(f,'cloth',130);hands(f,54);legs(f,'cloth',110);boots(f,90,.50);torso(f,'steel',120,1.03)
    f.g('pauld','steel',90,lambda p:(np.where(p[:,0:1]<0,[[5,2]],[[12,2]]),np.full(len(p),.75)));f.ell((.225,1.475,-.02),(.115,.080,.105),sym=True);f.box((.25,1.36,-.02),(.2,.06,.2),op=1,sym=True)
    f.g('tass','cloth',90,skirt,3,.016,8);f.lathe((0,0,0),[(0,1.02),(.155,1.02),(.235,.72),(0,.72)],r=.012);belt(f,'gold',1.01,.158,30)
    cape(f,'accent',150,1.50,.62,.40,.030,9,cut=.06)
    f.g('lance','wood',30,21);f.cone((0,0,-.62),(0,0,2.05),.026,.017);f.g('tip','steel',20,21);f.cone((0,0,2.02),(0,0,2.34),.040,.004);f.g('pen','accent',40,21);f.ext((0,.0,1.78),[(0,.11),(.44,.05),(.30,0),(.44,-.05),(0,-.11)],.010,rot=(90,0,0));return f
def guard():
    """Heavy guard: full plate, a wall of a shield, a broad axe."""
    f=Fig();head(f,190);crop(f,60);beard(f,60);arms(f,'steel',170,.074,.062,.046);hands(f,60,.044);legs(f,'steel',150,.100,.074);boots(f,110,.46,'steel');torso(f,'steel',170,1.14)
    f.g('pauld','steel',150,lambda p:(np.where(p[:,0:1]<0,[[5,2]],[[12,2]]),np.full(len(p),.75)));f.ell((.240,1.485,-.02),(.145,.100,.135),sym=True);f.box((.27,1.36,-.02),(.2,.07,.2),op=1,sym=True);f.g('ptrim','gold',90,lambda p:(np.where(p[:,0:1]<0,[[5,2]],[[12,2]]),np.full(len(p),.75)));f.tor((.245,1.435,-.02),.128,.014,sym=True)
    f.g('tab','accent',130,skirt,3,.02,7);f.lathe((0,0,0),[(0,1.02),(.172,1.02),(.262,.50),(0,.50)],r=.012);belt(f,'gold',1.01,.174,40)
    cape(f,'cloth',200,1.50,.20,.42,.030,8,cut=.06)
    f.g('haft','wood',24,21);f.cone((0,0,-.70),(0,0,1.10),.026,.026);f.g('axe','steel',90,21);f.ext((0,.12,.90),[(-.12,-.05),(.17,-.24),(.24,0),(.17,.24),(-.12,.05)],.022,edge=.10,rot=(0,90,90));f.cone((0,0,1.05),(0,0,1.36),.034,.004)
    def m(f):
        P=[(-.27,.44),(0,.50),(.27,.44),(.27,-.20),(0,-.56),(-.27,-.20)];f.g('wall','cloth',70,7);f.ext((0,-.06,0),P,.030);f.g('wrim','gold',120,7);f.ext((0,-.06,.0),[(x*1.07,y*1.05) for x,y in P],.036);f.ext((0,-.06,.0),[(x*.90,y*.92) for x,y in P],.2,op=1);f.g('mark','accent',50,7);f.box((0,-.06,.034),(.045,.36,.014),.004);f.box((0,.05,.034),(.19,.045,.014),.004)
    shield(f,(-.28,.12,-.95),m,.10);return f
def queen():
    """The queen: a tall crown, hair to the waist, a gown and a great cloak, a sceptre that burns."""
    f=Fig();head(f,420,1.10);long(f,520,1.10,1.15,1.25);crown(f,520,1.10,9,.098,.17);arms(f,'cloth',260,.052,.044,.032);hands(f,150,.034)
    f.g('bod','cloth',260);f.ell((0,1.33,-.03),(.158,.17,.108));f.ell((.062,1.345,-.115),(.066,.066,.058),sym=True,k=.04);f.ell((0,1.10,-.01),(.108,.16,.088),k=.07);f.ell((.09,1.45,-.02),(.10,.045,.062),sym=True,k=.05)
    f.g('gown','cloth',420,lambda p:(np.zeros((len(p),2),int),np.ones(len(p))),3,.026,9);f.lathe((0,0,.02),[(0,1.08),(.115,1.08),(.185,.90),(.285,.50),(.40,.10),(.42,.02),(0,.02)],r=.014)
    f.g('hem','gold',160,0,3,.026,9);f.lathe((0,0,.02),[(.36,.0),(.432,.0),(.426,.07),(.36,.07)],r=.010);f.g('girdle','gold',120,0);f.tor((0,1.045,-.004),.118,.022);f.ext((0,.80,-.215),[(-.030,.24),(.030,.24),(.040,-.26),(-.040,-.26)],.016,rot=(17,0,0))
    cape(f,'accent',620,1.52,.05,.62,.026,9,cut=.10,z=.03);f.g('coll','gold',260,2);f.lathe((0,1.50,.0),[(.115,-.02),(.215,.13),(.245,.24),(.225,.24),(.195,.14),(.095,-.01)],r=.006);f.box((0,1.6,-.36),(.4,.3,.32),op=1)
    f.g('staff','gold',90,21);f.cone((0,0,-.80),(0,0,1.02),.019,.019);f.tor((0,0,1.16),.105,.020,rot=(0,0,90));f.g('gem','trim',60,21);f.ell((0,0,1.16),(.055,.055,.075));return f
def king():
    """The king: broad, bearded, crowned, in plate, with a long train and a great sword. He stands alone."""
    f=Fig();head(f,460,1.16);long(f,420,1.16,.42,1.15);beard(f,260,1.16);crown(f,620,1.16,8,.112,.115);arms(f,'steel',360,.080,.066,.048);hands(f,190,.046);legs(f,'steel',260,.104,.076);boots(f,240,.48,'steel');torso(f,'steel',360,1.18)
    f.g('pauld','gold',420,lambda p:(np.where(p[:,0:1]<0,[[5,2]],[[12,2]]),np.full(len(p),.75)));f.ell((.252,1.485,-.02),(.150,.095,.135),sym=True);f.ell((.300,1.425,-.02),(.125,.075,.120),sym=True,k=.01);f.box((.27,1.33,-.02),(.25,.07,.2),op=1,sym=True)
    f.g('tab','cloth',420,skirt,3,.024,7);f.lathe((0,0,0),[(0,1.02),(.180,1.02),(.290,.34),(0,.34)],r=.012);f.g('tabt','gold',160,skirt,3,.024,7);f.lathe((0,0,0),[(.24,.33),(.300,.33),(.292,.39),(.23,.39)],r=.010);f.g('panel','accent',90,skirt);f.ext((0,.68,-.245),[(-.085,.32),(.085,.32),(.10,-.32),(0,-.40),(-.10,-.32)],.022,rot=(10,0,0));belt(f,'gold',1.01,.184,110)
    # the train: a wide cloak that runs out on the ground behind him
    f.g('train','accent',900,hang(1.3,.9),3,.022,8);f.lathe((0,0,-.02),[(.10,1.52),(.27,1.44),(.36,1.05),(.44,.60),(.56,.12),(.525,.12),(.405,.60),(.325,1.05),(.235,1.42),(.08,1.48)],r=.008);f.ext((0,.050,.78),[(-.40,.52),(.40,.52),(.56,-.30),(.42,-.52),(0,-.60),(-.42,-.52),(-.56,-.30)],.035,rot=(-90+4,0,0),k=.10);f.box((0,.8,-.44),(.9,1.1,.46),op=1,k=.03)
    f.g('ermine','cloth',420,0);f.ext((0,.052,.78),[(-.40,.50),(-.48,.50),(-.65,-.32),(-.48,-.60),(0,-.69),(.48,-.60),(.65,-.32),(.48,.50),(.40,.50),(.54,-.29),(.40,-.49),(0,-.57),(-.40,-.49),(-.54,-.29)],.042,rot=(-86,0,0))
    f.g('fur','cloth',300,2,4,.03,16);f.tor((0,1.485,-.01),.155,.070);f.ell((.20,1.49,.02),(.14,.062,.115),sym=True,k=.05)
    f.g('blade','steel',110,21);f.ext((0,0,.72),[(-.050,-.58),(.050,-.58),(.042,.42),(0,.56),(-.042,.42)],.016,edge=.04,rot=(90,0,0));f.g('hilt','gold',150,21);f.cone((-.19,0,.13),(.19,0,.13),.026,.026);f.cone((0,0,-.13),(0,0,.13),.022,.022);f.ell((0,0,-.17),(.044,.044,.044));return f
def low():
    """One of the thousands behind: the same man as the infantry, very light."""
    f=Fig();f.g('head','skin',14,4);f.ell((0,1.70,-.06),(.085,.12,.10));f.g('hair','hair',12,4);f.ell((0,1.745,-.03),(.105,.105,.115));f.g('body','cloth',38,skirt2);f.ell((0,1.36,-.02),(.215,.17,.135));f.lathe((0,0,0),[(0,1.3),(.17,1.3),(.150,1.0),(.23,.64),(0,.64)],r=.01,k=.04);f.g('back','cloth',20,hang());f.ell((0,1.18,.10),(.225,.36,.06));f.g('legs','skin',12);f.cone((.13,.68,-.02),AN,.080,.055,sym=True);f.g('shaft','wood',8,21);f.cone((0,0,-.7),(0,0,1.45),.026,.022);f.g('pt','steel',8,21);f.cone((0,0,1.36),(0,0,1.68),.06,.005)
    def m(f):f.g('sh','cloth',14,7);f.ell((0,0,-.02),(.30,.30,.055));f.g('bs','trim',6,7);f.ell((0,0,.03),(.12,.12,.04))
    shield(f,(-.35,.25,-.9),m);return f
def horse():
    f=Fig();f.g('coat','coat',620);f.ell((0,1.30,.02),(.265,.285,.56));f.ell((0,1.34,.56),(.270,.290,.36),k=.12);f.ell((0,1.30,-.48),(.245,.300,.32),k=.12);f.ell((0,1.16,-.66),(.18,.20,.18),k=.08)
    f.bez((0,1.42,-.58),(0,1.62,-.78),(0,1.90,-.98),.215,.118,k=.10);f.ell((0,1.90,-1.06),(.098,.125,.150),k=.05);f.cone((0,1.86,-1.12),(0,1.64,-1.42),.092,.058,k=.04);f.ell((0,1.625,-1.45),(.058,.060,.070),k=.03)
    f.cone((.055,2.00,-1.00),(.075,2.15,-1.01),.032,.008,sym=True,k=.015)
    for z,up,kn,an,ho in((0,(.17,1.12,-.58),(.150,.62,-.50),(.140,.24,-.47),(.145,.05,-.55)),(1,(.17,1.05,.66),(.145,.64,.82),(.140,.24,.80),(.140,.05,.72))):
        f.cone(up,kn,.120 if z else .098,.062,sym=True,k=.08);f.cone(kn,an,.055,.040,sym=True,k=.03);f.cone(an,ho,.042,.050,sym=True,k=.02)
    f.g('hoof','mane',90);f.cone((.145,.10,-.52),(.145,.035,-.555),.050,.066,sym=True);f.cone((.140,.10,.75),(.140,.035,.715),.050,.066,sym=True);f.box((0,-.1,0),(.5,.1,1),op=1)
    f.g('mane','mane',170,'knn',1,.03,16)
    for i in range(7):
        t=i/6;a=(0,2.03-.50*t,-.98+.42*t);f.cone(a,(.0,a[1]+.02,a[2]+.10),.050,.045,k=.05);f.cone((.045,a[1]-.02,a[2]+.07),(.125,a[1]-.20,a[2]+.10),.045,.018,k=.04)
    f.cone((0,2.02,-1.05),(0,1.86,-1.24),.040,.014,k=.03)
    f.g('tail','mane',110,'knn',1,.03,16);f.bez((0,1.46,.90),(0,1.38,1.08),(0,.95,1.07),.055,.095);f.cone((0,.95,1.07),(0,.42,1.04),.092,.020,k=.04)
    # a long cloth over the back, hemmed in gold
    f.g('drape','accent',330,'barrel',4,.02,7)
    def shell(m,d,lo):
        f.ell((0,1.30,.02),(.265+d,.285+d,.56+d));f.ell((0,1.34,.56),(.270+d,.290+d,.36+d),k=.12);f.ell((0,1.30,-.48),(.245+d,.300+d,.32+d),k=.12)
        for x in(-1,1):f.ell((x*.225,.98,.12),(.085+d*.5,.46,.66+d),k=.14)
        f.ell((0,1.0,.0),(.235,.62,1.5),op=1,k=.02);f.box((0,lo-.6,0),(.9,.6,1.6),op=1);f.box((0,1.3,-1.18),(.9,.9,.38),op=1)
    shell('cloth',.030,.70);f.g('dhem','cloth',230,'barrel',4,.02,7);shell('accent',.040,.70);f.box((0,1.61,0),(.9,.80,1.6),op=1)
    f.g('saddle','leather',90,0);f.ell((0,1.60,-.04),(.19,.075,.26));f.ell((0,1.65,.17),(.15,.09,.07),k=.09);f.ell((0,1.65,-.25),(.08,.10,.06),k=.09);f.g('chamf','steel',70,5);f.cone((0,1.94,-1.17),(0,1.74,-1.42),.080,.050);f.box((0,1.70,-1.10),(.2,.2,.18),rot=(50,0,0),op=1);f.g('rein','accent',40,'knn');f.tor((0,1.77,-1.28),.088,.012,rot=(-40,0,0));return f
FIG=dict(foot=pawn,archer=bishop,rider=rider,guard=guard,queen=queen,ruler=king,low=low,horse=horse)
if __name__=='__main__':
    from PIL import Image
    who=sys.argv[1].split(',');W,H=420,640;o=Image.new('RGB',(W*2*len(who),H))
    for i,n in enumerate(who):
        f=FIG[n]();s=f.s
        # weapons into the hand, as he stands
        F=pose21()[21];Mi=np.linalg.inv(np.r_[F,[[0,0,0,1]]])
        for q in s.pr:
            if q.layer in [g['l'] for g in f.G if g['b']==21]:
                M=np.r_[np.array(q.M[:]).reshape(3,4),[[0,0,0,1]]]@Mi
                for k,v in enumerate(M[:3].ravel()):q.M[k]=v
                c=np.linalg.inv(np.r_[F,[[0,0,0,1]]]@np.eye(4));b=F[:3,:3]@np.array(q.bc[:])+F[:3,3]
                for k in range(3):q.bc[k]=b[k]
        for j,y in enumerate((3.6,.55)):o.paste(Image.fromarray(render(s,W,H,y,1.1 if n=='horse' else 1.0,1.45 if n=='horse' else 1.32)),((i*2+j)*W,0))
    o.save('/tmp/fig.png')
