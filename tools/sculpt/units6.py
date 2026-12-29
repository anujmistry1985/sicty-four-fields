# The rook is a walking castle: a war elephant with a battlemented tower. The queen rides a dragon.
from units5 import *
def elephantC():
    s=eleB()
    # plates over the brow and shoulders
    s.layer('plate');s.ext((0,1.10,.655),[(-.15,.14),(.15,.14),(.12,-.10),(.05,-.30),(-.05,-.30),(-.12,-.10)],.030,rot=(-20,0,0),m='steel',k=0)
    for q in(-1,1):s.layer('sp%d'%q);s.ell((q*.10,1.14,.70),(.03,.03,.03),m='gold',k=0)
    # the platform, slung over his back
    s.layer('sad');s.box((0,1.125,-.12),(.33,.035,.40),.02,m='dwood',k=0);s.layer('gird')
    for z in(-.36,.12):
        for q in(-1,1):s.box((q*.375,.86,z),(.018,.28,.035),.008,rot=(0,0,q*8),m='gold',k=0)
    # the tower: four walls, flared out under the battlements, open above
    c=(0,1.36,-.12);s.layer('wall',4,.008,14);s.box((c[0],c[1],c[2]),(.285,.22,.345),.012,m='stone',k=0);s.box((0,1.50,c[2]),(.345,.075,.405),.012,m='stone',k=.05);s.box((0,1.52,c[2]),(.270,.22,.330),.006,m='stone',op=1,k=0)
    s.layer('mer')
    W,D=.318,.378
    for i in(-1,0,1):
        for q in(-1,1):s.box((i*.255,1.625,c[2]+q*D),(.066,.075,.028),.008,m='stone',k=0)
    for i in(-.5,.5):
        for q in(-1,1):s.box((q*W,1.625,c[2]+i*.27),(.028,.075,.066),.008,m='stone',k=0)
    s.layer('band');s.box((0,1.425,c[2]),(.352,.014,.412),.006,m='gold',k=0);s.box((0,1.45,c[2]),(.27,.2,.33),.0,m='gold',op=1,k=0)
    s.layer('cloth')
    for q in(-1,1):s.box((q*.298,1.27,c[2]),(.010,.15,.13),.004,m='team',k=0);s.box((0,1.27,c[2]+q*.358),(.12,.15,.010),.004,m='team',k=0)
    return s
UN6=[('elephant',elephantC,4600,.0085,(-.62,-.02,-.80,.62,1.74,1.16))]+[u for u in UN5 if u[0]!='elephant']
if __name__=='__main__':
    from PIL import Image
    o=Image.new('RGB',(1500,640))
    for i,(f,y) in enumerate(((elephantC,.6),(elephantC,3.7),(dragonR,3.7))):
        s=f();s.pack();a=np.zeros((640,500,3),np.uint8);cam=np.array([y,.8,3,1.1],np.float32);lib.render(a.ctypes.data_as(C.c_void_p),500,640,fp(cam),fp(s.MA),len(BN));o.paste(Image.fromarray(a),(i*500,0))
    o.save('/tmp/fig.png')
