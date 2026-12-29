# True scale: men are two metres tall, so the rook is a siege tower and the king stands in a great crowned car.
from units6 import *
def wheel(s,x,y,z,r,w=.05):
    s.lathe((0,0,0),[(0,-w),(r,-w),(r,w),(0,w)],r=.006,m='dwood',k=0) if False else None
    with s.at((x,y,z),rot=(0,0,90)):s.tor((0,0,0),r*.88,r*.13,m='dwood',k=0);s.ell((0,0,0),(r*.28,w*1.5,r*.28),m='gold',k=0)
    for i in range(4):
        a=i*math.pi/4;s.cone((x,y+math.sin(a)*r*.85,z+math.cos(a)*r*.85),(x,y-math.sin(a)*r*.85,z-math.cos(a)*r*.85),r*.06,r*.06,m='wood',k=0)
def tower():
    s=N();s.layer('base');s.box((0,.26,0),(.40,.05,.44),.012,m='dwood',k=0);s.layer('wh')
    for x in(-1,1):
        for z in(-.28,.28):wheel(s,x*.43,.17,z,.17)
    s.layer('body',4,.012,12)
    s.ext((0,.92,0),[(-.36,-.64),(.36,-.64),(.27,.42),(-.27,.42)],.335,m='stone',k=0)
    s.layer('cut');s.layer('fl')
    for y,w in((.62,.345),(.98,.315),(1.30,.292)):s.box((0,y,0),(w,.026,w+.03),.006,m='dwood',k=0)
    s.layer('win')
    for y,w in((.80,.36),(1.14,.36)):
        for x in(-.13,.13):
            for q in(-1,1):s.box((x,y,q*w*.94),(.030,.070,.02),.004,m='dark',k=0)
    # the flared head and its battlements, open on top
    s.layer('head',4,.010,14);s.box((0,1.46,0),(.40,.085,.42),.014,m='stone',k=0);s.box((0,1.40,0),(.33,.06,.36),.014,m='stone',k=.05);s.box((0,1.53,0),(.315,.10,.335),.006,m='stone',op=1,k=0);s.layer('mer')
    for i in(-1,0,1):
        for q in(-1,1):s.box((i*.30,1.62,q*.38),(.085,.095,.04),.010,m='stone',k=0)
    for i in(-.5,.5):
        for q in(-1,1):s.box((q*.36,1.62,i*.30),(.04,.095,.085),.010,m='stone',k=0)
    s.layer('band');s.box((0,1.385,0),(.41,.018,.43),.006,m='gold',k=0)
    s.layer('ban')
    for q in(-1,1):s.box((0,.98,q*.365),(.12,.34,.012),.004,m='team',k=0);s.box((q*.345,.98,0),(.012,.34,.13),.004,m='team',k=0)
    s.layer('pole');s.cone((0,.24,.44),(0,.20,.95),.022,.022,m='wood',k=0);s.box((0,.20,.95),(.34,.022,.022),.004,m='wood',k=0);return s
def car():
    s=N();s.layer('base');s.box((0,.27,0),(.44,.06,.52),.016,m='dwood',k=0);s.layer('wh')
    for x in(-1,1):
        for z in(-.34,.0,.34):wheel(s,x*.48,.18,z,.18)
    s.layer('t1');s.box((0,.42,0),(.42,.10,.50),.014,m='stone',k=0);s.layer('g1');s.box((0,.525,0),(.44,.016,.52),.006,m='gold',k=0);s.layer('t2');s.box((0,.62,-.02),(.33,.10,.38),.014,m='stone',k=0);s.layer('g2');s.box((0,.725,-.02),(.35,.016,.40),.006,m='gold',k=0);s.layer('t3');s.lathe((0,.73,-.02),[(0,0),(.30,0),(.27,.16),(0,.16)],r=.008,m='stone',k=0)
    s.layer('clo');s.box((0,.60,.45),(.15,.12,.05),.006,rot=(-38,0,0),m='team',k=0)
    for q in(-1,1):s.box((q*.435,.42,0),(.012,.09,.30),.004,m='team',k=0)
    # the crown itself, open to the sky, with the king standing in it
    s.layer('cr');s.lathe((0,.90,-.02),[(.30,-.04),(.345,-.04),(.385,.16),(.345,.16)],r=.010,m='gold',k=0);s.tor((0,.88,-.02),.335,.034,m='gold',k=0)
    for i in range(8):
        a=i/8*6.28318+.3927;R,Q=.36,.455;p=(math.sin(a)*R,1.02,-.02+math.cos(a)*R);q=(math.sin(a)*Q,1.42,-.02+math.cos(a)*Q);s.cone(p,q,.105,.018,m='gold',k=.02);s.ell(q,(.042,.042,.042),m='gold',k=0)
    s.layer('jew')
    for i in range(8):a=i/8*6.28318;s.ell((math.sin(a)*.372,.98,-.02+math.cos(a)*.372),(.036,.044,.036),m='team',k=0)
    s.layer('pole');s.cone((0,.26,.50),(0,.22,1.05),.022,.022,m='wood',k=0);s.box((0,.22,1.0),(.30,.02,.02),.004,m='wood',k=0);return s
def seat():
    """The king's seat on the mountain: low at the back, so that he can be seen from behind."""
    s=N();s.layer('st',4,.014,12);s.box((0,.06,0),(.62,.06,.58),.02,m='stone',k=0);s.box((0,.16,-.02),(.50,.05,.46),.02,m='stone',k=0);s.layer('ch');s.box((0,.46,-.04),(.30,.26,.27),.02,m='dwood',k=0);s.box((0,.80,-.31),(.33,.24,.045),.02,m='dwood',k=0);s.layer('cu');s.ell((0,.73,.0),(.28,.05,.25),m='team',k=0);s.layer('go')
    for q in(-1,1):s.box((q*.34,.74,-.02),(.045,.26,.30),.02,m='wood',k=0);s.box((q*.34,1.01,-.02),(.060,.022,.32),.01,m='gold',k=0);s.ell((q*.34,1.05,.28),(.065,.065,.065),m='gold',k=0);s.ell((q*.31,1.08,-.31),(.055,.075,.055),m='gold',k=0)
    s.box((0,1.045,-.31),(.34,.018,.055),.008,m='gold',k=0);return s
S_=dict(hut=900,stall=700,shrine=3000,logs=400,buffalo=500,elephant=3400,banner=300)
UN7=[(n,f,S_.get(n,t),h,b) for n,f,t,h,b in UN6]+[('tower',tower,3600,.0085,(-.62,-.02,-.62,.62,1.78,1.02)),('seat',seat,1800,.008,(-.66,-.02,-.62,.66,1.20,.62)),('car',car,5200,.0085,(-.64,-.02,-.66,.64,1.52,1.12))]
if __name__=='__main__':
    from PIL import Image
    o=Image.new('RGB',(1600,560))
    for i,(f,y) in enumerate(((seat,.6),(seat,3.7),(car,.6),(car,3.7))):
        s=f();s.pack();a=np.zeros((560,400,3),np.uint8);cam=np.array([y,.8,3,1.0],np.float32);lib.render(a.ctypes.data_as(C.c_void_p),400,560,fp(cam),fp(s.MA),len(BN));o.paste(Image.fromarray(a),(i*400,0))
    o.save('/tmp/fig.png')
