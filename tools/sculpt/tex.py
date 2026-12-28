import cairocffi as c, numpy as np, math
from PIL import Image, ImageFilter
rng=np.random.default_rng(4);N=1024
def pn(N,f,seed,oct=5,ax=1):
    r=np.random.default_rng(seed);o=np.zeros((N,N));a=1
    for k in range(oct):
        fx,fy=int(f*2**k),max(1,int(f*ax*2**k));g=r.random((fy,fx));y,x=np.mgrid[0:N,0:N];u=x*fx/N;v=y*fy/N;i=u.astype(int);j=v.astype(int);u=u-i;v=v-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
        G=lambda a,b:g[(j+b)%fy,(i+a)%fx];o+=a*((G(0,0)*(1-u)+G(1,0)*u)*(1-v)+(G(0,1)*(1-u)+G(1,1)*u)*v);a*=.5
    return (o-o.min())/(o.max()-o.min())
# scrollwork: S-vines ending in spirals with acanthus leaves, tileable
sf=c.ImageSurface(c.FORMAT_A8,N,N);x=c.Context(sf);x.set_line_cap(c.LINE_CAP_ROUND)
def leaf(px,py,a,L,W):
    x.save();x.translate(px,py);x.rotate(a);x.move_to(0,0);x.curve_to(L*.25,-W,L*.7,-W*.9,L,0);x.curve_to(L*.7,W*.25,L*.3,W*.35,0,0);x.fill();x.restore()
def spiral(px,py,a,R,s,turns=1.7):
    n=90;pts=[]
    for i in range(n+1):
        t=i/n;r=R*(1-t)**1.05+R*.06;th=a+s*t*turns*2*math.pi;pts.append((r,th))
    cx,cy=px-math.cos(a)*(R*1.06),py-math.sin(a)*(R*1.06)
    for i in range(n):
        t=i/n;p,q=pts[i],pts[i+1];x.set_line_width(15*(1-t*.65));x.move_to(cx+math.cos(p[1])*p[0],cy+math.sin(p[1])*p[0]);x.line_to(cx+math.cos(q[1])*q[0],cy+math.sin(q[1])*q[0]);x.stroke()
        if i%13==6 and t<.62:leaf(cx+math.cos(p[1])*p[0],cy+math.sin(p[1])*p[0],p[1]+s*.75,R*.42*(1-t*.6),R*.16)
    x.arc(cx,cy,R*.13,0,7);x.fill()
def motif():
    for (gx,gy,m) in((256,256,1),(768,256,-1),(256,768,-1),(768,768,1)):
        for k in range(4):
            a=k*math.pi/2+math.pi/4*0;px,py=gx+math.cos(a)*0,gy+math.sin(a)*0
        spiral(gx+m*118,gy-6,0 if m>0 else math.pi,112,m);spiral(gx-m*118,gy+6,math.pi if m>0 else 0,112,m)
        for s in(1,-1):
            leaf(gx,gy+s*128,s*math.pi/2,118,30);leaf(gx,gy+s*128,s*math.pi/2+.55,86,22);leaf(gx,gy+s*128,s*math.pi/2-.55,86,-22)
            x.arc(gx,gy+s*122,15,0,7);x.fill()
        for s in(1,-1):
            leaf(gx+256,gy,(0 if s>0 else math.pi),74,20);leaf(gx+256,gy,(0 if s>0 else math.pi)+.7,84,24);leaf(gx+256,gy,(0 if s>0 else math.pi)-.7,84,-24)
        x.arc(gx+256,gy,17,0,7);x.fill();x.arc(gx,gy+256,13,0,7);x.fill()
for ox in(-N,0,N):
    for oy in(-N,0,N):x.save();x.translate(ox,oy);motif();x.restore()
sf.flush();R=np.frombuffer(sf.get_data(),np.uint8).reshape(N,sf.get_stride())[:,:N].copy()
R=np.asarray(Image.fromarray(R).filter(ImageFilter.GaussianBlur(1.4)))
G=pn(N,56,3,4,.12);G=1-np.abs(2*G-1);G=(G-G.min())/np.ptp(G)
v=pn(N,5,9,7);w=pn(N,6,11,6);B=1-np.abs(2*pn(N,4,12,6)-1);B=B**5*.75+v*.45;B/=B.max()
im=np.stack([R,(G*255).astype(np.uint8),(B*255).astype(np.uint8)],-1);Image.fromarray(im).resize((512,512),Image.LANCZOS).save('../site/detail.png')
# crack decal
sf=c.ImageSurface(c.FORMAT_A8,512,512);x=c.Context(sf);r=np.random.default_rng(8)
def crack(px,py,a,L,w,d):
    n=max(3,int(L/11))
    for i in range(n):
        a+=r.normal(0,.33);qx,qy=px+math.cos(a)*11,py+math.sin(a)*11;x.set_line_width(max(.7,w*(1-i/n)));x.move_to(px,py);x.line_to(qx,qy);x.stroke();px,py=qx,qy
        if d and r.random()<.2:crack(px,py,a+r.choice([-1,1])*r.uniform(.5,1.1),L*(1-i/n)*.6,w*.6*(1-i/n),d-1)
x.set_line_cap(c.LINE_CAP_ROUND)
for i in range(11):crack(256,256,i*2*math.pi/11+r.normal(0,.15),r.uniform(130,235),8,2)
sf.flush();A=np.frombuffer(sf.get_data(),np.uint8).reshape(512,sf.get_stride())[:,:512].copy();Image.fromarray(A).resize((256,256),Image.LANCZOS).save('../site/crack.png')
