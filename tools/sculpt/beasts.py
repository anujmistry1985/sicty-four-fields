from sculpt import *
# kind: 0 plain 1 fur 2 cloth 3 ornament-metal 4 feather/scale 5 stone
def mats(light):
    if light: return dict(
        skin=(.88,.84,.76,0,.75,0,1),skin2=(.97,.95,.9,0,.8,0,1),shade=(.55,.47,.4,0,.8,0,1),dark=(.16,.13,.13,0,.35,0,0),nose=(.5,.3,.3,0,.35,0,0),
        cloth=(.80,.78,.74,0,.85,0,2),cloth2=(.17,.36,.40,0,.8,0,2),lin=(.96,.95,.92,0,.9,0,2),
        armor=(.86,.84,.80,.55,.32,0,3),gold=(.95,.72,.34,1,.26,0,0),steel=(.78,.82,.86,1,.22,0,0),wood=(.36,.23,.15,0,.55,0,0),
        base=(.88,.86,.82,.05,.28,0,5),horn=(.72,.62,.5,0,.5,0,0),eye=(.45,1,.93,0,.2,1,6),glow=(.45,1,.93,0,.3,1,0),glow2=(1,.82,.45,0,.3,.8,0),cable=(.2,.24,.27,.6,.4,0,0),teeth=(.95,.92,.85,0,.4,0,0))
    return dict(
        skin=(.20,.17,.19,0,.65,0,1),skin2=(.42,.33,.33,0,.7,0,1),shade=(.09,.075,.09,0,.7,0,1),dark=(.04,.035,.04,0,.3,0,0),nose=(.07,.05,.06,0,.25,0,0),
        cloth=(.36,.045,.085,0,.8,0,2),cloth2=(.10,.07,.12,0,.8,0,2),lin=(.30,.27,.31,0,.85,0,2),
        armor=(.17,.16,.19,.8,.34,0,3),gold=(.72,.36,.2,1,.3,0,0),steel=(.42,.42,.48,1,.24,0,0),wood=(.12,.08,.08,0,.5,0,0),
        base=(.10,.09,.115,.15,.22,0,5),horn=(.30,.24,.22,0,.4,0,0),eye=(1,.16,.30,0,.2,1,6),glow=(1,.16,.30,0,.3,1,0),glow2=(1,.42,.16,0,.3,.8,0),cable=(.10,.09,.11,.7,.35,0,0),teeth=(.8,.72,.62,0,.35,0,0))
def lerp(a,b,t):return tuple(np.array(a)+(np.array(b)-np.array(a))*t)
def pedestal(s,r=.5):
    s.layer('base');q=r/.5
    s.lathe((0,0,0),[(0,0),(.49*q,0),(.51*q,.035),(.49*q,.075),(.43*q,.092),(.455*q,.12),(.44*q,.16),(.38*q,.185),(0,.185)],r=.006,m='base',b='root')
    s.layer('basering');s.tor((0,.093,0),.438*q,.014,m='gold',b='root');s.tor((0,.188,0),.375*q,.012,m='gold',b='root')
    s.layer('baseglow');s.tor((0,.04,0),.512*q,.008,m='glow',b='root')
    for i in range(8):
        a=i*math.pi/4;s.ell((.445*q*math.sin(a),.135,.445*q*math.cos(a)),(.017,.017,.017),m='gold',b='root',l='basering')
def robe(s,w=1,waist=.95,m='cloth',folds=13,amp=.03,trim='gold'):
    s.layer('robe',3,amp,folds)
    s.lathe((0,0,0),[(0,.17),(.385*w,.17),(.375*w,.24),(.315*w,.42),(.25*w,.65),(.2*w,.85),(.185*w,waist),(0,waist)],r=.012,m=m,b='skirt',k=.03)
    s.lathe((0,0,0),[(.2*w,.215),(.6*w,.215),(.6*w,.262),(.2*w,.262)],m=trim,b='skirt',op=2,k=.004)
    s.lathe((0,0,0),[(.2*w,.285),(.6*w,.285),(.6*w,.297),(.2*w,.297)],m=trim,b='skirt',op=2,k=.003)
def tabard(s,m='cloth2',w=.11,z=.36,top=.95):
    # front hanging panel with glowing seam
    s.layer('tab',4,.012,6)
    s.ext((0,0,0),[(-w,-.36),(0,-.43),(w,-.36),(w*.8,.36),(-w*.8,.36)],.012,m=m,b='skirt',rot=(-15.5,0,0)) if 0 else None
    with s.at((0,.62,.315),rot=(-15,0,0)):
        s.ext((0,0,0),[(-w,-.33),(0,-.41),(w,-.33),(w*.75,.36),(-w*.75,.36)],.014,m=m,b='skirt')
        s.layer('tabtrim')
        for sg in(1,-1): s.cone((sg*w,-.33,.012),(sg*w*.75,.36,.012),.009,.009,m='gold',b='skirt')
        s.cone((w,-.33,.012),(0,-.41,.012),.009,.009,m='gold',b='skirt');s.cone((-w,-.33,.012),(0,-.41,.012),.009,.009,m='gold',b='skirt')
        s.layer('tabglow');s.cone((0,-.3,.014),(0,.2,.014),.006,.006,m='glow',b='skirt')
        for y in(-.2,-.05,.1):
            s.cone((0,y,.014),(.045,y+.05,.014),.005,.005,m='glow',b='skirt');s.cone((0,y,.014),(-.045,y+.05,.014),.005,.005,m='glow',b='skirt')
def torso(s,w=1,m='armor',y=0,d=1,belt=True,gem=True):
    s.layer('torso')
    s.ell((0,1.2+y,.0),(.225*w,.23,.175*d),m=m,b='chest',k=.05);s.ell((0,1.08+y,.05),(.17*w,.17,.15*d),m=m,b='chest',k=.06)
    s.ell((0,.98+y,.0),(.185*w,.08,.165*d),m=m,b='chest',k=.05)
    s.cone((0,1.36+y,.13*d),(0,.98+y,.215*d),.018,.014,m='gold',b='chest',k=.02)
    s.layer('torsotrim')
    if belt:
        s.tor((0,.955+y,0),.2*w,.024,m='gold',b='chest');s.tor((0,.915+y,0),.21*w,.014,m='wood',b='chest')
        s.ell((0,.95+y,.21*w),(.045,.045,.025),m='gold',b='chest')
    if gem:
        s.layer('gem');s.tor((0,1.235+y,.178*d),.05,.013,m='gold',b='chest',rot=(82,0,0));s.layer('gemg');s.ell((0,1.235+y,.18*d),(.04,.04,.024),m='glow',b='chest')
def pauldron(s,x=.29,y=1.36,r=.125,lames=3,m='armor',z=0):
    s.layer('paul')
    for i in range(lames):
        s.ell((x+i*.028,y-i*.055,z),(r*(1-.05*i),r*(.8-.1*i),r*(1.12-.05*i)),rot=(0,0,-18-10*i),m=m,b='armL',k=.0,sym=True)
        s.tor((x+.02+i*.03,y-.045-i*.055,z),r*(.93-.05*i),.008,rot=(0,0,-18-10*i),m='gold',b='armL',k=0,sym=True)
def arm(s,side,E,H,m='cloth2',puff=True,r=.062,glove='armor',Sx=.27,Sy=1.33,cuff=True):
    sg=1 if side=='L' else -1;a='arm'+side;f='fore'+side;Sx*=sg;E=(E[0]*sg,E[1],E[2]);H=(H[0]*sg,H[1],H[2]);Sp=(Sx,Sy,0)
    s.piv[a]=Sp;s.piv[f]=E;s.hand=H
    s.layer('sleeve'+side,1 if m in('skin','shade') else 4,.014,26 if m in('skin','shade') else 9)
    s.cone(Sp,E,r*1.15,r*.95,m=m,b=a,k=.03);s.cone(E,lerp(E,H,.8),r*.95,r*.7,m=m,b=f,k=.03)
    if puff:
        s.layer('puff'+side)
        c=lerp(Sp,E,.45);s.ell(c,(r*1.75,r*2.1,r*1.75),m='cloth',b=a,k=.02)
        for j in range(7):
            an=j*2*math.pi/7;o=(math.cos(an)*r*1.72,0,math.sin(an)*r*1.72)
            s.bez((c[0]+o[0]*.35,c[1]+r*2,c[2]+o[2]*.35),(c[0]+o[0]*1.75,c[1],c[2]+o[2]*1.75),(c[0]+o[0]*.35,c[1]-r*2,c[2]+o[2]*.35),.011,.011,m='gold',b=a,k=.008)
    s.layer('glove'+side)
    if cuff:
        s.cone(lerp(E,H,.42),lerp(E,H,.82),r*1.45,r*.85,m=glove,b=f,k=.01);
        s.layer('cuffg'+side);s.ell(lerp(E,H,.40),(r*1.5,r*1.5,r*1.5),m='gold',b=f,k=0) if 0 else None
    return H
def grip(s,H,side,m='armor',ax='y',R=.026):
    f='fore'+side;s.layer('hand'+side);sg=1 if side=='L' else -1
    s.ell((H[0]+sg*.028,H[1],H[2]-.02),(.035,.055,.045),m=m,b=f,k=.02)
    rot={'y':(0,0,0),'x':(0,0,90),'z':(90,0,0)}[ax]
    for i in range(4):
        o=(i-1.5)*.027;c=(H[0],H[1]+o,H[2]) if ax=='y' else ((H[0]+o,H[1],H[2]) if ax=='x' else (H[0],H[1],H[2]+o))
        s.tor(c,R,.0145,rot=rot,m=m,b=f,k=.006)
    s.ell((H[0]-sg*.01,H[1]+.05,H[2]+.02),(.016,.03,.016),m=m,b=f,k=.02)
def openhand(s,H,side,m='armor'):
    f='fore'+side;s.layer('hand'+side);s.ell(H,(.045,.03,.05),m=m,b=f,k=.02)
    for i in range(4):
        x=H[0]+(i-1.5)*.026;s.bez((x,H[1],H[2]+.03),(x+(i-1.5)*.008,H[1]-.005,H[2]+.085),(x+(i-1.5)*.012,H[1]+.045,H[2]+.105),.014,.007,m=m,b=f,k=.012)
    sg=1 if side=='L' else -1;s.bez((H[0]-sg*.04,H[1],H[2]),(H[0]-sg*.08,H[1]+.01,H[2]+.02),(H[0]-sg*.075,H[1]+.05,H[2]+.04),.014,.008,m=m,b=f,k=.012)
def neck(s,y=1.42,h=.13,r=.085,m='skin',fur=True,gorget=True,cables=True):
    s.layer('neck',1 if fur else 0,.016,30);s.cone((0,y-.05,-.01),(0,y+h,.01),r*1.2,r,m=m,b='neck',k=.03)
    if gorget:
        s.layer('gorget');s.lathe((0,y-.05,0),[(.0,0),(.2,-.02),(.17,.03),(.125,.075),(.13,.095),(.105,.095),(.0,.05)],r=.006,m='armor',b='chest');s.tor((0,y+.045,0),.122,.011,m='gold',b='chest',l='gorget',k=0)
    if cables:
        s.layer('cable')
        for a in(150,180,210,125,235):
            q=math.radians(a);sx,cz=math.sin(q),math.cos(q)
            s.bez((sx*.15,y-.02,cz*.15),(sx*.2,y+.1,cz*.22),(sx*.09,y+h+.09,cz*.1),.012,.010,m='cable' if a!=180 else 'glow',b='neck',k=0)
def eyes(s,x,y,z,r=.03,rim='dark',brow=True,rot=0,br=None,slit=0):
    s.layer('eyerim');s.ell((x,y,z-r*.15),(r*1.45,r*1.25,r*.9),rot=(0,rot,0),m=rim,b='head',sym=True)
    s.layer('eye');s.ell((x*1.03,y,z+r*.38),(r,r*.86,r*.72),rot=(0,rot,0),m='eye',b='head',sym=True)
    s.layer('pupil');q=math.radians(rot);pw=(r*.40,r*.42) if not slit else (r*.17,r*.62)
    s.ell((x*1.03+math.sin(q)*r*.56,y,z+r*.38+math.cos(q)*r*.56),(pw[0],pw[1],r*.22),rot=(0,rot,0),m='dark',b='head',sym=True)
    if brow:
        s.layer('brow');s.bez((x*.45,y+r*.75,z+r*.9),(x*1.0,y+r*1.75,z+r*1.15),(x*1.75,y+r*1.6,z-r*.4),r*.42,r*.2,m=br or 'shade',b='head',sym=True)
def cape(s,m='cloth',top=1.42,w=1,trim='gold',collar=None,L=.21):
    s.layer('cape',3,.034,15)
    s.lathe((0,0,-.02),[(.21*w,top-.03),(.30*w,1.2),(.33*w,.9),(.42*w,.5),(.5*w,L),(.475*w,L),(.39*w,.5),(.305*w,.9),(.27*w,1.2),(.17*w,top-.03)],r=.007,m=m,b='cape',k=.02)
    s.box((0,.8,.42),(.6,.9,.40),m=m,b='cape',op=1,k=.03)
    if collar:
        s.layer('collar',1,.04,15);
        for i in range(13):
            a=math.radians(-125+i*250/12+180);s.ell((math.sin(a)*.235*w,top-.04,math.cos(a)*.185*w-.01),(.085,.075,.085),m=collar,b='chest',k=.05)
def horse_neck(s): pass
# ---------- heads (origin = head centre) ----------
def head_layer(s,a=.013,f=30,d=1): s.layer('head',d,a,f);s.bone='head'
def ear_tri(s,x,y,z,w,h,tilt=12,m='skin',inn='shade',t=.022,yaw=20,lean=-8):
    s.layer('ears',1,.008,34,k=.02)
    s.ext((x,y,z),[(-w,0),(-w*.75,h*.5),(0,h),(w*.85,h*.42),(w,0),(0,-.03)],t,bev=.014,m=m,b='earL',rot=(lean,yaw,-tilt),k=.03,sym=True)
    s.ext((x+.004,y+.02,z+t*1.1),[(-w*.55,0),(-w*.4,h*.45),(0,h*.78),(w*.5,h*.4),(w*.55,0)],t*.6,bev=.004,m=inn,b='earL',rot=(lean,yaw,-tilt),k=.012,op=1,sym=True)
    s.ext((x+.004,y+.02,z+t*.5),[(-w*.55,0),(-w*.4,h*.45),(0,h*.78),(w*.5,h*.4),(w*.55,0)],t*1.6,m=inn,b='earL',rot=(lean,yaw,-tilt),k=.012,op=2,sym=True)
    s.piv['earL']=(x,y,z)
def whisk(s,x,y,z,L=.16):
    pass
def head_hare(s):
    head_layer(s)
    s.ell((0,.01,-.01),(.125,.14,.145),m='skin',k=.05);s.ell((0,-.045,.10),(.08,.07,.085),m='skin2',k=.06);s.ell((.045,-.06,.125),(.05,.045,.05),m='skin2',k=.03,sym=True)
    s.ell((.085,-.045,.03),(.06,.075,.07),m='skin',k=.05,sym=True);s.ell((0,.06,.09),(.055,.05,.06),m='skin',k=.05)
    s.ell((0,-.12,.06),(.055,.035,.07),m='skin2',b='jaw',k=.03)
    s.layer('nose');s.ell((0,-.018,.19),(.024,.017,.016),m='nose');s.box((0,-.108,.158),(.016,.02,.006),.004,m='teeth')
    s.layer('ears',1,.006,40,k=.02)
    s.ell((.088,.33,-.05),(.052,.21,.026),rot=(-12,18,-11),m='skin',b='earL',sym=True);s.ell((.09,.33,-.028),(.034,.17,.022),rot=(-12,18,-11),m='shade',b='earL',op=1,k=.01,sym=True)
    s.ell((.09,.33,-.035),(.036,.175,.03),rot=(-12,18,-11),m='nose',b='earL',op=2,k=.01,sym=True);s.piv['earL']=(.065,.13,-.02)
    eyes(s,.082,.03,.095,.031,rot=38)
    s.layer('ering');s.tor((.105,.24,-.035),.05,.008,m='gold',b='earL',rot=(-12,18,-11),sym=False);s.tor((.108,.28,-.04),.056,.007,m='glow',b='earL',rot=(-12,18,-11))
def head_fox(s,big=1,wolf=False):
    head_layer(s,.015 if not wolf else .024,28 if not wolf else 20)
    s.ell((0,.01,-.02),(.135,.125,.14),m='skin',k=.05);s.cone((0,-.02,.08),(0,-.055,.265 if not wolf else .25),.078 if not wolf else .09,.036 if not wolf else .05,m='skin',k=.05)
    s.ell((0,.045,.09),(.07,.05,.08),m='skin',k=.05)
    s.ell((.115,-.05,.02),(.065,.09,.06),rot=(0,0,25),m='skin2',k=.04,sym=True);s.cone((.14,-.05,.01),(.215,-.13,-.02),.045,.008,m='skin2',k=.04,sym=True);s.cone((.12,-.1,.02),(.165,-.2,0),.045,.008,m='skin2',k=.04,sym=True)
    s.cone((0,-.085,.08),(0,-.1,.215),.05,.026,m='skin2',b='jaw',k=.025)
    s.ell((0,-.09,.2),(.05,.028,.12),m='skin2',op=2,k=.02)
    s.layer('nose');s.ell((0,-.03,.298 if not wolf else .295),(.026 if not wolf else .034,.021,.02),m='nose')
    for x in(.022,.04):s.cone((x,-.082,.262 if x<.03 else .235),(x,-.118,.262 if x<.03 else .235),.008,.002,m='teeth',sym=True)
    ear_tri(s,.09,.09,-.02,.062,.2 if not wolf else .17,tilt=16)
    eyes(s,.07,.035,.088,.028,rot=24,slit=0 if wolf else 1)
def head_horse(s,dark=False,plain=False):
    # neck+head; origin at poll
    s.layer('head',1,.006 if not plain else .0012,34);s.bone='head'
    s.bez((0,-.42,-.10),(0,-.13,-.17),(0,.02,.0),.165,.10,m='skin',b='neck',k=.05)
    s.ell((0,0,.03),(.095,.105,.115),m='skin',k=.05);s.ell((.05,-.075,.055),(.05,.10,.085),rot=(35,0,0),m='skin',k=.04,sym=True)
    s.cone((0,-.02,.08),(0,-.235,.27),.088,.058,m='skin',k=.05);s.ell((0,-.255,.29),(.062,.055,.062),m='shade',k=.04)
    s.ell((.034,-.24,.325),(.018,.024,.014),rot=(20,30,0),m='dark',k=.012,op=1,sym=True);s.ell((.034,-.24,.318),(.022,.028,.02),rot=(20,30,0),m='dark',k=.012,op=2,sym=True)
    s.cone((0,-.15,.1),(0,-.30,.235),.05,.036,m='shade',b='jaw',k=.03)
    s.layer('ears',0,0,1,k=.01);s.ell((.055,.135,-.02),(.026,.075,.022),rot=(-10,20,-12),m='skin',b='earL',sym=True);s.ell((.057,.135,-.002),(.014,.052,.014),rot=(-10,20,-12),m='dark',b='earL',op=1,k=.008,sym=True);s.piv['earL']=(.05,.07,-.01)
    s.layer('mane',1,.022 if not plain else .008,26)
    P=[(0,.12,-.0),(0,.09,-.09),(0,.02,-.155),(0,-.07,-.2),(0,-.16,-.235),(0,-.26,-.26),(0,-.36,-.275)]
    for i,p in enumerate(P):s.bez((0,p[1],p[2]+.05),(0,p[1]+.045,p[2]-.05),(.035*(-1)**i,p[1]-.09,p[2]-.09),.045,.008,m='shade' if dark else 'skin2',b='neck' if i>2 else 'head',k=.035)
    s.bez((0,.13,.03),(.02,.15,.12),(.03,.03,.17),.03,.006,m='shade' if dark else 'skin2',b='head',k=.03)
    eyes(s,.083,-.005,.098,.029,rot=62,brow=True)
    if plain:return
    # chamfron plate
    s.layer('cham');
    with s.at((0,-.075,.172),rot=(-41,0,0)):
        s.ext((0,0,0),[(-.05,.13),(.05,.13),(.062,.04),(.04,-.12),(0,-.15),(-.04,-.12),(-.062,.04)],.014,bev=.01,m='armor')
        s.layer('chamt');s.cone((0,.11,.018),(0,-.13,.018),.009,.008,m='gold');s.ell((0,.075,.022),(.026,.026,.016),m='gold');s.layer('chamg');s.ell((0,.075,.034),(.015,.015,.012),m='glow')
    if not dark:
        s.layer('spike');s.cone((0,-.0,.16),(0,.24,.33),.024,.003,m='gold');
        for i in range(5):
            t=.1+i*.16;s.tor((0,-.0+.24*t,.16+.17*t),.0235*(1-t*.8),.0045,rot=(35,0,0),m='steel',l='spike',k=0)
    else:
        s.layer('horns',4,.01,30);s.bez((.07,.08,0),(.2,.22,-.1),(.235,.02,-.13),.043,.034,m='horn',k=.01,sym=True);s.bez((.235,.02,-.13),(.25,-.14,-.10),(.19,-.1,.07),.034,.008,m='horn',k=.01,sym=True)
        s.layer('hornr');s.tor((.12,.128,-.035),.043,.008,rot=(0,0,-45),m='gold',sym=True)
    s.layer('bridle');s.tor((0,-.165,.215),.076,.008,rot=(50,0,0),m='gold');s.ell((.077,-.165,.215),(.014,.018,.018),m='gold',sym=True)
def mitre(s,y=.13,lean=0):
    s.layer('mitre',0,0,1)
    pts=[(-.125,0),(.125,0),(.155,.13),(.10,.27),(0,.385),(-.10,.27),(-.155,.13)]
    with s.at((0,y,-.03),rot=(lean,0,0)):
        s.ext((0,0,.055),pts,.02,bev=.014,m='cloth',rot=(8,0,0),b='head',k=0);s.ext((0,0,-.055),pts,.02,bev=.014,m='cloth',rot=(-8,0,0),b='head',k=0)
        s.ell((0,.03,0),(.14,.13,.085),m='cloth2',b='head',k=.02)
        s.layer('mitret')
        for z,r in((.078,8),(-.078,-8)):
            with s.at((0,0,z),rot=(r,0,0)):
                for a,b in zip(pts[1:],pts[2:]+pts[:1]):s.cone((*a,0),(*b,0),.010,.010,m='gold',b='head',k=0)
                s.cone((0,.06,0),(0,.34,0),.012,.010,m='gold',b='head',k=0);s.cone((-.08,.2,0),(.08,.2,0),.011,.011,m='gold',b='head',k=0)
        s.tor((0,.012,0),.128,.02,m='gold',b='head',k=0)
        s.layer('mitreg');s.ell((0,.2,.112),(.024,.03,.016),m='glow',b='head');s.ell((0,.40,.0),(.02,.03,.02),m='glow2',b='head')
def head_owl(s):
    s.layer('head',1,.012,24);s.bone='head'
    s.ell((0,.0,-.01),(.165,.155,.15),m='skin',k=.05);s.ell((.07,.005,.105),(.082,.092,.04),rot=(0,18,0),m='skin2',k=.02,sym=True);s.ell((0,-.12,.03),(.13,.08,.12),m='skin2',k=.05)
    s.bez((.02,.07,.15),(.09,.12,.14),(.18,.19,.05),.03,.006,m='shade',k=.02,sym=True,b='earL');s.piv['earL']=(.05,.1,.1)
    s.layer('beak');s.bez((0,.02,.145),(0,.0,.215),(0,-.075,.18),.028,.004,m='horn');s.ell((0,-.055,.155),(.014,.018,.014),m='dark',b='jaw')
    eyes(s,.073,.01,.128,.04,rot=16,brow=False,rim='gold')
    s.layer('mono');s.tor((.076,.01,.165),.06,.008,m='gold',rot=(90,16,0))
    mitre(s,.12)
def head_raven(s):
    s.layer('head',1,.012,24);s.bone='head'
    s.ell((0,.01,-.01),(.125,.13,.145),m='skin',k=.05);s.ell((0,-.1,.03),(.1,.1,.1),m='skin',k=.05)
    for i in range(7):
        a=(i-3)*.4;s.cone((math.sin(a)*.08,-.1,.03+math.cos(a)*.06),(math.sin(a)*.15,-.27,.03+math.cos(a)*.13),.04,.005,m='shade',b='neck',k=.03)
    s.layer('beak');s.bez((0,.02,.10),(0,.045,.31),(0,-.075,.44),.06,.006,m='horn');s.bez((0,-.035,.10),(0,-.03,.26),(0,-.075,.38),.04,.005,m='dark',b='jaw',k=.0)
    s.bez((.03,.05,.13),(.03,.055,.2),(.01,.035,.27),.012,.004,m='gold',sym=True)
    eyes(s,.082,.035,.092,.026,rot=45)
    s.piv['earL']=(.05,.1,0);mitre(s,.095)
def head_bear(s):
    head_layer(s,.02,20)
    s.ell((0,.01,-.01),(.18,.165,.165),m='skin',k=.06);s.ell((0,-.05,.13),(.088,.075,.11),m='skin2',k=.06);s.ell((0,.07,.10),(.1,.05,.07),m='skin',k=.05);s.ell((.11,-.05,.02),(.09,.11,.1),m='skin',k=.05,sym=True)
    s.ell((0,-.115,.10),(.07,.04,.1),m='skin2',b='jaw',k=.03)
    s.layer('nose');s.ell((0,-.018,.238),(.038,.028,.022),m='dark');s.cone((.035,-.09,.205),(.035,-.125,.21),.009,.003,m='teeth',sym=True)
    s.layer('ears',1,.012,26,k=.02);s.ell((.145,.145,-.03),(.058,.062,.03),rot=(0,20,-20),m='skin',b='earL',sym=True);s.ell((.147,.142,-.005),(.034,.036,.02),rot=(0,20,-20),m='shade',b='earL',op=1,k=.01,sym=True);s.piv['earL']=(.12,.11,-.03)
    eyes(s,.078,.03,.128,.029,rot=20)
def towerhelm(s,y=.14,R=.165):
    s.layer('helm',4,.006,18)
    s.lathe((0,y,-.02),[(0,0),(R*.86,-.02),(R*.93,.02),(R*.88,.10),(R*1.06,.135),(R*1.06,.16),(0,.16)],r=.008,m='armor',b='head')
    s.cren((0,y+.2,-.02),R*.98,.026,.055,7,.036,-.005,m='armor',b='head',k=0)
    s.layer('helmt');s.tor((0,y+.0,-.02),R*.93,.013,m='gold',b='head',k=0);s.tor((0,y+.148,-.02),R*1.09,.013,m='gold',b='head',k=0)
    s.layer('helmg')
    for i in range(7):
        a=(i+.5)*2*math.pi/7;s.box((math.sin(a)*R*.915,y+.062,-.02+math.cos(a)*R*.915),(.008,.028,.008),.003,rot=(0,math.degrees(a),0),m='glow2',b='head')
def head_bull(s):
    head_layer(s,.014,24)
    s.ell((0,.03,-.01),(.155,.15,.155),m='skin',k=.06);s.cone((0,.0,.08),(0,-.12,.19),.115,.088,m='skin',k=.06);s.ell((0,-.135,.215),(.092,.07,.06),m='shade',k=.04)
    s.ell((.045,-.125,.268),(.02,.017,.018),m='dark',op=1,k=.01,sym=True);s.ell((0,-.19,.13),(.07,.045,.09),m='shade',b='jaw',k=.03);s.ell((0,.12,.08),(.09,.06,.07),m='shade',k=.04)
    s.layer('ring');s.tor((0,-.185,.268),.036,.0085,m='gold',rot=(80,0,0))
    s.layer('horns',4,.008,34);s.bez((.12,.10,0),(.33,.10,.0),(.36,.34,.09),.05,.006,m='horn',k=.02,sym=True);s.layer('hornr');s.tor((.185,.112,.002),.049,.011,rot=(0,0,75),m='gold',sym=True)
    s.layer('ears',1,.008,30,k=.02);s.ell((.2,.035,-.02),(.085,.036,.022),rot=(0,20,-14),m='skin',b='earL',sym=True);s.piv['earL']=(.13,.04,-.02)
    eyes(s,.098,.03,.108,.029,rot=38)
def coronet(s,y=.1,R=.115,z=-.03,n=8,h=.11,m='gold',spike=False,rot=-8):
    s.layer('crown')
    with s.at((0,y,z),rot=(rot,0,0)):
        s.lathe((0,0,0),[(R-.012,-.02),(R+.008,-.02),(R+.014,.03),(R-.006,.03)],r=.005,m=m,b='head')
        for i in range(n):
            a=i*2*math.pi/n;q=1.25 if i%2==0 else .8
            p=(math.sin(a)*R,.02,math.cos(a)*R);e=(math.sin(a)*(R+.035),.02+h*q,math.cos(a)*(R+.035))
            s.cone(p,e,.017 if not spike else .02,.006 if not spike else .003,m=m,b='head',k=.01)
            if not spike:s.ell(e,(.0145,.0145,.0145),m='glow' if i%2==0 else m,b='head',k=0)
        s.layer('crowng')
        for i in range(n):
            a=(i+.5)*2*math.pi/n;s.ell((math.sin(a)*(R+.01),.005,math.cos(a)*(R+.01)),(.011,.011,.011),m='glow' if i%2 else 'glow2',b='head')
def head_lynx(s):
    head_layer(s,.010,34)
    s.ell((0,.01,-.01),(.118,.122,.125),m='skin',k=.05);s.ell((0,-.04,.09),(.052,.045,.055),m='skin2',k=.04);s.ell((.03,-.052,.108),(.034,.03,.032),m='skin2',k=.02,sym=True);s.ell((0,.012,.10),(.032,.05,.03),m='skin',k=.03)
    s.cone((.085,-.05,.02),(.15,-.17,.0),.052,.006,m='skin2',k=.04,sym=True);s.cone((.09,-.03,.0),(.185,-.09,-.03),.045,.006,m='skin',k=.04,sym=True)
    s.ell((0,-.092,.07),(.036,.024,.05),m='skin2',b='jaw',k=.02)
    s.layer('nose');s.ell((0,-.014,.138),(.018,.012,.011),m='nose')
    ear_tri(s,.075,.075,-.02,.05,.135,tilt=20);s.layer('tuft');s.bez((.12,.2,-.035),(.15,.27,-.04),(.135,.34,-.075),.011,.002,m='dark',b='earL',sym=True)
    eyes(s,.054,.018,.088,.027,rot=20,slit=1);s.layer('mark');s.bez((.05,-.01,.108),(.062,-.05,.1),(.085,-.085,.07),.006,.002,m='dark',sym=True)
    coronet(s,.10,.092,-.02)
def head_cobra(s):
    s.layer('hood',2,.003,34);s.bone='head'
    s.ell((0,-.13,-.075),(.265,.31,.045),m='skin',b='neck',k=.05);s.ell((0,-.12,.035),(.2,.25,.075),m='skin2',b='neck',op=1,k=.05)
    s.ell((0,-.14,-.03),(.2,.26,.05),m='cloth',b='neck',op=2,k=.05)
    s.bez((0,-.42,.0),(0,-.2,-.09),(0,-.01,-.02),.085,.07,m='skin2',b='neck',k=.04)
    s.layer('head',2,.0025,44)
    s.ell((0,.02,.03),(.098,.072,.13),m='skin',k=.04);s.ell((0,.0,.13),(.066,.046,.075),m='skin',k=.05);s.ell((.05,.045,.07),(.035,.03,.055),m='skin',k=.03,sym=True)
    s.ell((0,-.035,.075),(.066,.025,.105),m='skin2',b='jaw',k=.015)
    s.layer('fang');s.cone((.032,-.015,.175),(.03,-.075,.182),.0085,.0015,m='teeth',sym=True);s.bez((0,-.03,.18),(0,-.045,.24),(.02,-.075,.27),.006,.003,m='glow',b='jaw')
    eyes(s,.066,.042,.098,.027,rot=48,brow=True,slit=1)
    s.layer('hoodg');
    s.bez((.045,-.10,-.028),(.16,-.02,-.03),(.15,-.17,-.028),.009,.009,m='glow',b='neck',k=0,sym=True);s.bez((.15,-.17,-.028),(.12,-.27,-.025),(.045,-.10,-.028),.009,.009,m='glow',b='neck',k=0,sym=True)
    s.piv['earL']=(.1,0,0);coronet(s,.085,.078,-.01,h=.12,rot=-4)
def head_stag(s):
    head_layer(s,.010,32)
    s.ell((0,.01,-.01),(.112,.12,.13),m='skin',k=.05);s.cone((0,-.01,.07),(0,-.095,.25),.082,.05,m='skin',k=.05);s.ell((0,-.105,.262),(.05,.042,.036),m='skin2',k=.03)
    s.cone((0,-.09,.07),(0,-.145,.215),.045,.03,m='skin2',b='jaw',k=.03)
    for i in range(5):s.bez(((i-2)*.022,-.13,.12),((i-2)*.035,-.22,.15),((i-2)*.03,-.32+abs(i-2)*.035,.10),.026,.004,m='skin2',b='jaw',k=.025)
    s.layer('nose');s.ell((0,-.088,.294),(.03,.022,.014),m='dark')
    s.layer('ears',1,.006,34,k=.02);s.ell((.165,.055,-.03),(.085,.036,.018),rot=(0,18,22),m='skin',b='earL',sym=True);s.ell((.168,.052,-.012),(.06,.02,.014),rot=(0,18,22),m='shade',b='earL',op=1,k=.01,sym=True);s.piv['earL']=(.1,.03,-.03)
    s.layer('horns',4,.006,30)
    s.bez((.05,.11,-.01),(.17,.24,-.12),(.27,.46,-.02),.026,.016,m='horn',k=.012,sym=True);s.bez((.27,.46,-.02),(.30,.56,.02),(.255,.67,.06),.016,.005,m='horn',k=.012,sym=True)
    s.bez((.075,.15,-.03),(.10,.2,.07),(.075,.28,.13),.018,.004,m='horn',k=.012,sym=True);s.bez((.165,.28,-.075),(.17,.38,.0),(.13,.47,.05),.017,.004,m='horn',k=.012,sym=True);s.bez((.24,.4,-.04),(.35,.45,-.04),(.385,.56,.0),.016,.004,m='horn',k=.012,sym=True);s.bez((.2,.33,-.06),(.3,.33,-.12),(.35,.4,-.12),.014,.004,m='horn',k=.012,sym=True)
    s.layer('vein');s.bez((.062,.125,.012),(.17,.25,-.092),(.262,.46,.0),.006,.004,m='glow2',sym=True)
    eyes(s,.078,.025,.09,.026,rot=45)
    coronet(s,.10,.088,-.01,n=8,h=.10)
def head_wolf(s):
    head_fox(s,wolf=True)
    s.layer('mane',1,.03,17)
    for i in range(11):
        a=math.radians(40+i*28);s.bez((math.sin(a)*.1,-.04,math.cos(a)*.08-.05),(math.sin(a)*.22,-.08,math.cos(a)*.18-.05),(math.sin(a)*.25,-.27,math.cos(a)*.2-.03),.06,.008,m='shade' if i%2 else 'skin',b='neck',k=.05)
    coronet(s,.105,.105,-.03,n=9,h=.15,m='steel',spike=True)
# --------- weapons ----------
def blade(L,w,tip=.18):return [(-w,0),(-w*.92,L-tip),(0,L),(w*.92,L-tip),(w,0)]
def staff(s,H,y0=.2,y1=2.0,r=.015,m='wood'):
    s.layer('staff');s.cone((H[0],y0,H[2]),(H[0],y1,H[2]),r,r,m=m,b='weapon');s.piv['weapon']=H
    for y in(y0+.01,H[1]-.12,H[1]+.12,y1-.04):s.tor((H[0],y,H[2]),r+.004,.008,m='gold',b='weapon',k=0)
def finish(s,headc):
    s.piv.update(root=(0,0,0),skirt=(0,.2,0),chest=(0,.96,0),head=headc,cape=(0,1.38,-.12))
    s.piv.setdefault('neck',(0,1.42,0));s.piv['jaw']=(headc[0],headc[1]-.06,headc[2]+.02)
    e=s.piv.get('earL',(.1,.1,0));
    e=(e[0]+headc[0],e[1]+headc[1],e[2]+headc[2]);s.piv['earL']=e;s.piv['earR']=(-e[0],e[1],e[2])
    for k in('armL','foreL','armR','foreR'):s.piv.setdefault(k,(0,1,0))
    return s
def pawn(light):
    M=mats(light)
    if not light:M.update(skin=(.42,.17,.09,0,.7,0,1),shade=(.13,.06,.05,0,.7,0,1),skin2=(.62,.5,.42,0,.7,0,1))
    s=S(M);pedestal(s,.47);robe(s,.92,.95,'cloth',11,.026);tabard(s,'cloth2',.085)
    torso(s,.88);neck(s,1.40,.12,.08);
    H=arm(s,'R',(.38,1.08,.08),(.33,1.05,.31),'skin',True,.05,Sx=.23);staff(s,H,.2,1.98,.013)
    with s.at((H[0],1.95,H[2])):
        s.layer('blade');s.ext((0,0,0),[(-.02,-.02),(-.055,.07),(0,.32),(.055,.07),(.02,-.02)],.016,edge=.03,m='steel',b='weapon')
        if light:s.ext((0,-.02,0),[(.0,-.01),(.13,.06),(.15,.13),(.06,.05),(0,.04)],.012,edge=.02,m='steel',b='weapon');s.ext((0,-.02,0),[(.0,-.01),(-.13,.06),(-.15,.13),(-.06,.05),(0,.04)],.012,edge=.02,m='steel',b='weapon')
        else:s.ext((0,-.05,0),[(0,-.06),(.13,-.13),(.17,0),(.13,.12),(0,.05)],.012,edge=.03,m='steel',b='weapon')
        s.layer('bladeg');s.cone((0,.02,0),(0,.24,0),.008,.004,m='glow',b='weapon')
        s.layer('tassel',1,.012,40);s.cone((0,-.05,0),(0,-.17,0),.018,.04,m='cloth',b='weapon')
    grip(s,H,'R');H=arm(s,'L',(.36,1.08,.1),(.27,1.10,.30),'skin',True,.05,Sx=.23)
    s.layer('shield')
    with s.at((.235,1.09,.345),rot=(0,22,0)):
        s.ell((0,0,0),(.165,.165,.045),m='armor',b='foreL');s.tor((0,0,-.002),.16,.016,rot=(90,0,0),m='gold',b='foreL',k=0);s.ell((0,0,.035),(.045,.045,.035),m='gold',b='foreL',k=0)
        s.layer('shieldg');s.tor((0,0,.034),.085,.007,rot=(90,0,0),m='glow',b='foreL')
    pauldron(s,.235,1.345,.095,2)
    h=(0,1.665,.02)
    with s.at(h,1.12):(head_hare if light else head_fox)(s)
    return finish(s,h)
def knight(light):
    s=S(mats(light));pedestal(s,.5);robe(s,1,.95,'cloth',14,.03);tabard(s,'cloth2',.10);torso(s,1.05)
    s.layer('tasset')
    for i in range(6):
        a=math.radians(35+i*58);s.ext((math.sin(a)*.235,.84,math.cos(a)*.22),[(-.09,.09),(.09,.09),(.1,-.08),(0,-.14),(-.1,-.08)],.013,bev=.008,rot=(-16,math.degrees(a),0),m='armor',b='skirt')
    neck(s,1.42,.05,.12);H=arm(s,'R',(.42,1.10,.02),(.40,1.13,.28),'cloth2',False,.062)
    s.piv['weapon']=H;s.layer('blade');
    with s.at(H):
        s.ext((0,.10,0),blade(.98,.042,.16),.016,edge=.03,m='steel',b='weapon',rot=(0,90,0))
        s.layer('hilt');s.cone((0,-.1,0),(0,.1,0),.015,.015,m='wood',b='weapon');s.cone((0,.1,-.14),(0,.1,.14),.016,.016,m='gold',b='weapon',k=.01);s.ell((0,.1,.15),(.024,.024,.024),m='gold',b='weapon');s.ell((0,.1,-.15),(.024,.024,.024),m='gold',b='weapon');s.ell((0,-.125,0),(.03,.03,.03),m='gold',b='weapon')
        s.layer('bladeg');s.cone((0,.14,0),(0,.86,0),.0185,.013,m='glow',b='weapon')
    grip(s,H,'R');H=arm(s,'L',(.40,1.08,.08),(.32,1.02,.30),'cloth2',False,.062)
    with s.at((.31,.98,.37),rot=(-6,24,0)):
        s.layer('shield');s.ext((0,0,0),[(-.17,.22),(0,.25),(.17,.22),(.175,.02),(.11,-.2),(0,-.34),(-.11,-.2),(-.175,.02)],.02,bev=.014,m='armor',b='foreL')
        s.layer('shieldt');q=[(-.17,.22),(0,.25),(.17,.22),(.175,.02),(.11,-.2),(0,-.34),(-.11,-.2),(-.175,.02)]
        for a,b in zip(q,q[1:]+q[:1]):s.cone((*a,.008),(*b,.008),.013,.013,m='gold',b='foreL',k=0)
        s.layer('shieldg')
        s.bez((-.08,.12,.024),(0,-.02,.03),(.08,.12,.024),.009,.009,m='glow',b='foreL',k=0);s.cone((0,.05,.026),(0,-.22,.024),.009,.006,m='glow',b='foreL',k=0)
    pauldron(s,.285,1.36,.12,3);h=(0,1.84,.0)
    with s.at(h,1.12):head_horse(s,not light)
    s.piv['neck']=(0,1.42,-.06);return finish(s,h)
def bishop(light):
    M=mats(light)
    if not light:M.update(skin=(.09,.10,.16,0,.4,0,4),shade=(.06,.06,.11,0,.4,0,4))
    else:M.update(skin=(.84,.78,.68,0,.8,0,4),skin2=(.97,.95,.9,0,.8,0,4))
    s=S(M);pedestal(s,.48);robe(s,.95,1.0,'cloth',17,.03);tabard(s,'cloth2',.12)
    s.layer('torso',2,.01,13);s.ell((0,1.2,0),(.215,.25,.18),m='skin',b='chest',k=.05);s.ell((0,1.02,0),(.19,.12,.165),m='skin',b='chest',k=.05)
    s.layer('stole',4,.008,9);
    s.bez((.12,1.44,.02),(.17,1.25,.24),(.075,.92,.23),.036,.03,m='cloth2',b='chest',sym=True)
    s.layer('stolet');s.tor((0,.955,0),.2,.018,m='gold',b='chest');s.layer('gem');s.tor((0,1.22,.195),.048,.012,m='gold',b='chest',rot=(82,0,0));s.layer('gemg');s.ell((0,1.22,.195),(.036,.036,.022),m='glow',b='chest')
    cape(s,'cloth' if not light else 'cloth2',1.42,.9);neck(s,1.42,.12,.1,gorget=True)
    H=arm(s,'R',(.38,1.10,.06),(.34,1.10,.31),'cloth',False,.068,Sx=.25);staff(s,H,.2,1.86,.014,'gold')
    s.layer('croz');x,z=H[0],H[2]
    s.bez((x,1.84,z),(x-.02,2.18,z),(x+.12,2.2,z),.018,.017,m='gold',b='weapon');s.bez((x+.12,2.2,z),(x+.25,2.18,z),(x+.2,2.02,z),.017,.014,m='gold',b='weapon');s.bez((x+.2,2.02,z),(x+.14,1.94,z),(x+.075,2.0,z),.014,.010,m='gold',b='weapon')
    for i in range(5):
        a=i*.6-.6;s.cone((x+.12+math.sin(a)*.10,2.09+math.cos(a)*.1,z),(x+.12+math.sin(a)*.155,2.09+math.cos(a)*.155,z),.01,.003,m='gold',b='weapon',k=.008)
    s.layer('crozg');s.ell((x+.12,2.075,z),(.036,.045,.036),m='glow',b='weapon')
    grip(s,H,'R','skin2' if light else 'horn');H=arm(s,'L',(.36,1.08,.10),(.22,1.12,.33),'cloth',False,.068,Sx=.25);openhand(s,H,'L','skin2' if light else 'horn')
    s.layer('sleevedrop',3,.02,9)
    s.layer('orb');s.ell((H[0],H[1]+.105,H[2]+.05),(.03,.042,.03),m='glow2',b='foreL')
    h=(0,1.71,.02)
    with s.at(h,1.12):(head_owl if light else head_raven)(s)
    return finish(s,h)
def rook(light):
    M=mats(light)
    if not light:M.update(skin=(.22,.13,.11,0,.65,0,1))
    s=S(M);pedestal(s,.54);robe(s,1.12,.95,'cloth' if light else 'cloth2',12,.03);tabard(s,'cloth2' if light else 'cloth',.12);torso(s,1.32,d=1.22)
    s.layer('tasset')
    for i in range(7):
        a=math.radians(28+i*51);s.ext((math.sin(a)*.275,.80,math.cos(a)*.255),[(-.11,.12),(.11,.12),(.12,-.12),(-.12,-.12)],.018,bev=.01,rot=(-14,math.degrees(a),0),m='armor',b='skirt')
    neck(s,1.40,.10,.15);H=arm(s,'R',(.50,1.08,.05),(.44,1.04,.33),'skin',False,.088,Sx=.33);staff(s,H,.2,1.80,.02)
    s.layer('maul',4,.006,20);s.box((H[0],1.86,H[2]),(.105,.105,.19),.02,m='armor',b='weapon')
    s.layer('mault');
    for z in(-.15,.15):s.box((H[0],1.86,H[2]+z),(.118,.118,.022),.012,m='gold',b='weapon',k=0)
    s.ext((H[0],1.98,H[2]),[(-.03,-.02),(0,.13),(.03,-.02)],.03,m='gold',b='weapon');s.layer('maulg');s.box((H[0],1.86,H[2]),(.109,.04,.07),.01,m='glow',b='weapon');s.box((H[0],1.86,H[2]),(.04,.109,.07),.01,m='glow',b='weapon')
    grip(s,H,'R',R=.032);H=arm(s,'L',(.49,1.06,.05),(.46,.90,.26),'skin',False,.088,Sx=.33);s.layer('handL');s.ell(H,(.06,.065,.06),m='armor',b='foreL',k=.02)
    for i in range(4):s.ell((H[0]+(i-1.5)*.03,H[1]-.045,H[2]+.03),(.018,.028,.026),m='armor',b='foreL',k=.01)
    s.layer('paul',4,.006,18)
    s.ell((.36,1.36,0),(.165,.13,.18),rot=(0,0,-20),m='armor',b='armL',sym=True);s.ell((.40,1.27,0),(.14,.10,.16),rot=(0,0,-30),m='armor',b='armL',k=0,sym=True)
    with s.at((0,0,0)):
        s.cren((.375,1.49,0),.105,.022,.05,6,.026,-.005,rot=(0,0,-18),m='armor',b='armL',k=0,sym=True)
    s.layer('pault');s.tor((.372,1.45,0),.115,.012,rot=(0,0,-18),m='gold',b='armL',sym=True);s.tor((.39,1.31,0),.155,.012,rot=(0,0,-24),m='gold',b='armL',k=0,sym=True)
    s.layer('paulg');s.ell((.40,1.465,.0),(.05,.03,.05),m='glow2',b='armL',sym=True)
    h=(0,1.66,.05)
    with s.at(h,1.12):(head_bear if light else head_bull)(s)
    with s.at(h,1.12):towerhelm(s,.135 if light else .15)
    return finish(s,h)
def queen(light):
    M=mats(light)
    if not light:M.update(skin=(.10,.15,.13,0,.38,0,4),skin2=(.50,.42,.30,0,.4,0,4),shade=(.05,.07,.07,0,.4,0,4))
    else:M.update(skin2=(.98,.96,.92,0,.8,0,1),skin=(.80,.74,.66,0,.75,0,1))
    s=S(M);pedestal(s,.5);robe(s,1.05,.98,'cloth',19,.034);tabard(s,'cloth2',.10)
    s.layer('fart',3,.02,19);s.lathe((0,0,0),[(0,.90),(.25,.86),(.31,.80),(.32,.77),(.28,.76),(0,.80)],r=.012,m='cloth2',b='skirt');s.layer('fartt',3,.02,19);s.tor((0,.775,0),.315,.013,m='gold',b='skirt')
    s.layer('torso');s.ell((0,1.22,.0),(.185,.19,.145),m='armor',b='chest',k=.06);s.ell((.075,1.235,.075),(.085,.08,.08),m='armor',b='chest',k=.05,sym=True);s.lathe((0,0,0),[(0,.93),(.165,.93),(.135,1.02),(.16,1.14),(0,1.14)],r=.012,m='armor',b='chest',k=.04)
    s.layer('torsot');s.tor((0,.945,0),.172,.018,m='gold',b='chest')
    for i in range(4):s.cone((-.05,1.0+i*.045,.145+i*.004),(.05,1.03+i*.045,.147+i*.004),.006,.006,m='glow',b='chest',k=0)
    s.layer('gem');s.ell((0,1.30,.155),(.03,.036,.02),m='glow',b='chest');neck(s,1.40,.13,.062,gorget=False,cables=True)
    s.layer('ruff');
    with s.at((0,1.45,-.01),rot=(-6,0,0)):
        [s.ruff((0,.0+j*.034,0),.05,(.27 if light else .23)-j*.012,.0085,17+j*2,.017,.045,m='lin',b='chest',k=0) for j in range(3)];s.layer('rufft');s.tor((0,-.005,0),.075,.014,m='gold',b='chest')
    H=arm(s,'R',(.36,1.13,.04),(.36,1.12,.30),'cloth2',True,.046,Sx=.215);s.piv['weapon']=H
    with s.at(H):
        s.layer('blade');s.ext((0,.09,0),blade(1.02,.021,.25),.012,edge=.018,m='steel',b='weapon',rot=(0,90,0));s.layer('bladeg');s.cone((0,.12,0),(0,.95,0),.013,.006,m='glow',b='weapon')
        s.layer('hilt');s.cone((0,-.09,0),(0,.1,0),.012,.012,m='wood',b='weapon');s.cone((0,.08,-.1),(0,.08,.1),.009,.009,m='gold',b='weapon');s.tor((0,.07,0),.055,.007,m='gold',b='weapon',k=0);s.bez((0,.08,.055),(0,.02,.10),(0,-.09,.02),.008,.008,m='gold',b='weapon',k=0);s.bez((.055,.08,0),(.08,.02,.03),(0,-.09,0),.007,.007,m='gold',b='weapon',k=0);s.ell((0,-.105,0),(.022,.024,.022),m='gold',b='weapon')
    grip(s,H,'R','skin2',R=.022);H=arm(s,'L',(.36,1.12,.06),(.29,1.20,.30),'cloth2',True,.046,Sx=.215);openhand(s,H,'L','skin2')
    s.layer('orb');s.ell((H[0],H[1]+.125,H[2]+.05),(.052,.052,.052),m='glow',b='foreL');s.layer('orbr');s.tor((H[0],H[1]+.125,H[2]+.05),.072,.006,rot=(25,0,20),m='gold',b='foreL')
    cape(s,'cloth2',1.40,.86);h=(0,1.725,.04)
    with s.at(h,1.14):(head_lynx if light else head_cobra)(s)
    return finish(s,h)
def king(light):
    M=mats(light)
    if not light:M.update(skin=(.25,.24,.28,0,.7,0,1),skin2=(.5,.48,.5,0,.7,0,1))
    else:M.update(skin=(.80,.70,.56,0,.75,0,1))
    s=S(M);pedestal(s,.54);robe(s,1.08,.95,'cloth',16,.032);tabard(s,'cloth2',.12);torso(s,1.12,d=1.05)
    s.layer('tasset')
    for i in range(6):
        a=math.radians(38+i*57);s.ext((math.sin(a)*.25,.83,math.cos(a)*.235),[(-.1,.1),(.1,.1),(.11,-.09),(0,-.15),(-.11,-.09)],.014,bev=.008,rot=(-16,math.degrees(a),0),m='armor',b='skirt')
    cape(s,'cloth2' if light else 'cloth',1.42,1.08,collar='skin2' if light else 'shade');neck(s,1.42,.13,.1)
    H=arm(s,'R',(.40,1.10,.10),(.05,1.14,.40),'cloth',True,.062,Sx=.29);W=(0,1.14,.41);s.piv['weapon']=W
    s.layer('blade');
    with s.at((0,1.03,.41),rot=(180,0,0)):
        s.ext((0,0,0),blade(.83,.055,.16),.02,edge=.04,m='steel',b='weapon');s.layer('bladeg');s.cone((0,.04,0),(0,.66,0),.022,.016,m='glow',b='weapon')
    s.layer('hilt');s.cone((0,1.03,.41),(0,1.30,.41),.018,.018,m='wood',b='weapon');s.bez((0,1.04,.41),(.11,1.045,.41),(.19,.99,.41),.022,.014,m='gold',b='weapon',k=.01,sym=False);s.bez((0,1.04,.41),(-.11,1.045,.41),(-.19,.99,.41),.022,.014,m='gold',b='weapon',k=.01);s.ell((0,1.04,.41),(.04,.035,.035),m='gold',b='weapon');s.ell((0,1.325,.41),(.036,.036,.036),m='gold',b='weapon')
    grip(s,(-.0,1.13,.41),'R',R=.029);H=arm(s,'L',(.40,1.12,.10),(.05,1.22,.40),'cloth',True,.062,Sx=.29);grip(s,(0,1.225,.41),'L',R=.029)
    pauldron(s,.30,1.37,.125,3);h=(0,1.73,.05)
    with s.at(h,1.16):(head_stag if light else head_wolf)(s)
    return finish(s,h)
def smats(l):
    M=mats(l);b=(.93,.89,.80,0,.42,0,0) if l else (.50,.055,.075,.12,.36,0,0);d=(.80,.75,.66,0,.5,0,0) if l else (.24,.03,.045,.12,.4,0,0)
    M.update(skin=b,skin2=b,shade=d,cloth=b,base=b,horn=b,armor=b,dark=(.30,.26,.22,0,.5,0,0) if l else (.07,.015,.02,0,.4,0,0),gold=(.93,.66,.28,1,.34,0,0) if l else (.88,.50,.28,1,.36,0,0));return M
def sbase(s,r):
    q=r/.5;s.layer('base');s.lathe((0,0,0),[(0,0),(.5*q,0),(.515*q,.05),(.5*q,.13),(.43*q,.17),(.44*q,.21),(.40*q,.27),(.31*q,.33),(0,.33)],r=.008,m='base',b='root')
    s.layer('ring');s.tor((0,.175,0),.445*q,.022,m='gold',b='root')
def stem(s,pts,k=.03):
    P=np.array(pts);tt=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    from scipy.interpolate import PchipInterpolator as PI
    u=np.linspace(0,tt[-1],26);pts=[(float(a),float(b)) for a,b in zip(PI(tt,P[:,0])(u),PI(tt,P[:,1])(u))]
    s.layer('stem');s.lathe((0,0,0),[(0,pts[0][1])]+pts+[(0,pts[-1][1])],r=.008,m='cloth',b='root',k=k)
def collar(s,y,r,m='gold'):
    s.layer('col'+str(y));s.lathe((0,y,0),[(0,-.035),(r*.8,-.035),(r,0),(r*.8,.035),(0,.035)],r=.008,m=m,b='root')
def stat(t,l):
    s=S(smats(l));s.bone='root'
    if t==1:
        sbase(s,.46);stem(s,[(.29,.3),(.2,.42),(.15,.6),(.135,.8),(.17,.93)]);collar(s,.93,.25);s.layer('ball');s.ell((0,1.17,0),(.25,.25,.25),m='cloth',b='root')
    if t==4:
        sbase(s,.52);stem(s,[(.35,.3),(.29,.42),(.26,.7),(.255,.95),(.31,1.08)]);collar(s,1.08,.37);s.layer('top');s.lathe((0,0,0),[(0,1.1),(.33,1.1),(.375,1.16),(.375,1.3),(.25,1.3),(.25,1.24),(0,1.24)],r=.008,m='cloth',b='root');s.cren((0,1.37,0),.315,.062,.13,6,.066,-.06,m='cloth',b='root',k=0)
        s.layer('gl');s.lathe((0,1.24,0),[(0,0),(.235,0),(.235,.014),(0,.014)],m='dark',b='root')
    if t==3:
        sbase(s,.48);stem(s,[(.30,.3),(.2,.44),(.145,.7),(.125,1.0),(.16,1.13)]);collar(s,1.13,.26);collar(s,1.22,.19,'cloth');s.layer('mit');s.ell((0,1.50,0),(.235,.325,.235),m='cloth',b='root',k=.02)
        s.box((.10,1.63,0),(.24,.036,.4),.004,rot=(0,0,52),m='glow',b='root',op=1,k=.004);s.layer('mitg');s.ell((0,1.5,0),(.175,.26,.175),m='glow',b='root');s.layer('tip');s.ell((0,1.865,0),(.07,.07,.07),m='gold',b='root')
    if t==5:
        sbase(s,.51);stem(s,[(.33,.3),(.22,.46),(.155,.75),(.135,1.15),(.17,1.30)]);collar(s,1.30,.29);collar(s,1.39,.21,'cloth');s.layer('cup');s.lathe((0,0,0),[(0,1.4),(.15,1.4),(.18,1.55),(.265,1.76),(.225,1.77),(0,1.68)],r=.012,m='cloth',b='root')
        s.layer('pts')
        for i in range(8):
            a=(i+.5)*math.pi/4;s.cone((math.sin(a)*.235,1.72,math.cos(a)*.235),(math.sin(a)*.30,1.90,math.cos(a)*.30),.05,.026,m='cloth',b='root',k=.03);s.ell((math.sin(a)*.305,1.93,math.cos(a)*.305),(.046,.046,.046),m='gold',b='root',k=0)
        s.layer('dome');s.ell((0,1.72,0),(.19,.16,.19),m='cloth',b='root');s.layer('orb');s.ell((0,1.95,0),(.085,.085,.085),m='glow',b='root')
    if t==6:
        sbase(s,.54);stem(s,[(.36,.3),(.25,.46),(.18,.75),(.16,1.2),(.2,1.36)]);collar(s,1.36,.32);collar(s,1.46,.235,'cloth');s.layer('cup');s.lathe((0,0,0),[(0,1.46),(.17,1.46),(.2,1.6),(.28,1.84),(.25,1.88),(.12,1.98),(0,2.0)],r=.012,m='cloth',b='root');s.layer('cr');s.tor((0,1.845,0),.275,.026,m='gold',b='root')
        s.layer('cross')
        for r in(0,90):
            for z in(0,90,180,270):s.ext((0,2.23,0),[(-.035,0),(-.085,.215),(.085,.215),(.035,0)],.045,bev=.012,rot=(0,r,z),m='gold',b='root',k=.01) if r==0 else None
        s.ell((0,2.0,0),(.07,.06,.07),m='gold',b='root',k=.03);s.layer('gm');s.ell((0,2.23,0),(.045,.045,.07),m='glow',b='root')
    if t==2:
        sbase(s,.52);stem(s,[(.36,.3),(.31,.4),(.30,.48)]);collar(s,.50,.36)
        with s.at((0,1.42,-.10),2.15):head_horse(s,False,True)
    s.piv=dict(root=(0,0,0));return s
STATS=[(f'stat{t}'+('_l' if l else '_d'),(lambda l,t=t:stat(t,l)),l) for t in(1,2,3,4,5,6) for l in(True,False)]
ALL=[(f.__name__+('_l' if l else '_d'),f,l) for f in(pawn,knight,bishop,rook,queen,king) for l in(True,False)]
if __name__=='__main__':
    from PIL import Image
    import time
    sel=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else [a[0] for a in ALL]
    yaw=float(sys.argv[2]) if len(sys.argv)>2 else .45
    zoom=len(sys.argv)>3
    ims=[]
    if sel==['stat']:ALL=STATS;sel=[a[0] for a in STATS]
    for n,f,l in ALL:
        if n in sel:
            t=time.time();s=f(l);W,H=(330,560) if not zoom else (520,560)
            ims.append(render(s,W,H,yaw,*( (1.2,1.3) if not zoom else (1.72,.62))));print(n,len(s.pr),round(time.time()-t,1))
    c=6 if len(ims)>4 else len(ims);W=ims[0].shape[1];H=ims[0].shape[0];r=math.ceil(len(ims)/c);o=Image.new('RGB',(W*c,H*r))
    order=ims if len(ims)<=4 else ims[0::2]+ims[1::2]
    for i,m in enumerate(order):o.paste(Image.fromarray(m),((i%c)*W,(i//c)*H))
    o.save('sheet.png')
