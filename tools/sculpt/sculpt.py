import numpy as np, ctypes as C, sys, math, os, json
lib=C.CDLL('./sdf.so')
class PR(C.Structure): _fields_=[('type',C.c_int),('op',C.c_int),('layer',C.c_int),('bone',C.c_int),('mat',C.c_int),('pn',C.c_int),('k',C.c_float),('s',C.c_float),('M',C.c_float*12),('p',C.c_float*8),('poly',C.c_float*64),('bc',C.c_float*3),('br',C.c_float)]
class LY(C.Structure): _fields_=[('disp',C.c_int),('amp',C.c_float),('freq',C.c_float),('k',C.c_float)]
BN=['root','skirt','chest','head','jaw','armL','foreL','armR','foreR','earL','earR','cape','weapon','neck']
B={n:i for i,n in enumerate(BN)}
def Rm(r):
    a,b,c=[math.radians(v) for v in r]
    X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]])
    Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    return Y@X@Z
class S:
    def __init__(s,mats): s.pr=[];s.ly=[];s.ln={};s.mats=mats;s.mn=list(mats);s.T=np.eye(4);s.sc=1;s.piv={};s.bone='root'
    def layer(s,n,disp=0,amp=0,freq=1,k=.004):
        s.ln[n]=len(s.ly);s.ly.append((disp,amp,freq,k));s.cur=n;return s
    def at(s,o,sc=1,rot=(0,0,0)):
        M=np.eye(4);M[:3,:3]=Rm(rot)*sc;M[:3,3]=o;return _T(s,M,sc)
    def add(s,t,c,p,rot=(0,0,0),m=None,b=None,k=.02,l=None,op=0,poly=None,br=1,sym=False,R=None):
        if sym:
            for sg in (1,-1):
                bb=b or s.bone
                if sg<0:
                    bb=bb[:-1]+'R' if bb.endswith('L') and bb!='L' else bb
                s._add(t,c,p,rot,m,bb,k,l,op,poly,br,sg)
        else: s._add(t,c,p,rot,m,b or s.bone,k,l,op,poly,br,1)
    def _add(s,t,c,p,rot,m,b,k,l,op,poly,br,sg):
        F=np.eye(4);F[:3,:3]=Rm(rot);F[:3,3]=c
        W=s.T@F
        if sg<0:
            W=np.diag([-1,1,1,1.])@W   # mirrored frame; prim evaluated in mirrored local space
        I=np.linalg.inv(W);q=PR();q.type=t;q.op=op;q.layer=s.ln[l or s.cur];q.bone=B[b];q.mat=s.mn.index(m);q.k=k*s.sc;q.s=s.sc
        for i,v in enumerate(I[:3].ravel()):q.M[i]=v
        for i,v in enumerate(p):q.p[i]=v
        if poly is not None:
            q.pn=len(poly)
            for i,v in enumerate(np.array(poly).ravel()):q.poly[i]=v
        o=[0,0,0,1]
        if t==1:o=[p[0]/2,p[1]/2,p[2]/2,1]
        if t==2:o=[(p[3])/2,(p[4])/2,(p[5])/2,1]
        wc=W@np.array(o)
        for i in range(3):q.bc[i]=wc[i]
        q.br=br*s.sc;s.pr.append(q)
    def ell(s,c,r,**a): s.add(0,c,r,br=max(r),**a)
    def cone(s,P0,P1,r1,r2,**k):
        d=np.subtract(P1,P0);s.add(1,P0,[*d,r1,r2],br=np.linalg.norm(d)/2+max(r1,r2),**k)
    def bez(s,P0,P1,P2,r1,r2,**k):
        e=np.subtract(P1,P0);d=np.subtract(P2,P0);s.add(2,P0,[*e,*d,r1,r2],br=max(np.linalg.norm(d)/2,np.linalg.norm(e-d/2))+max(r1,r2),**k)
    def box(s,c,h,r=.01,**k): s.add(3,c,[*h,r],br=np.linalg.norm(h)+r,**k)
    def tor(s,c,R,r,**k): s.add(4,c,[R,r],br=R+r,**k)
    def lathe(s,c,poly,r=0,**k): s.add(5,c,[r],poly=poly,br=max(np.hypot(*q) for q in poly)+r,**k)
    def ext(s,c,poly,d,bev=.004,edge=0,**k): s.add(6,c,[d,bev,edge],poly=poly,br=max(np.hypot(*q) for q in poly)+d,**k)
    def ruff(s,c,R0,R1,t,n,amp,sl,**k): s.add(7,c,[R0,R1,t,n,amp,sl],br=R1+amp+t+abs(sl),**k)
    def cren(s,c,R,t,h,n,gap,y,**k): s.add(8,c,[R,t,h,n,gap,y],br=R+t+h,**k)
    def pack(s):
        s.A=(PR*len(s.pr))(*s.pr);s.LA=(LY*len(s.ly))(*[LY(*l) for l in s.ly])
        assert lib.psize()==C.sizeof(PR)
        lib.setup(s.A,len(s.pr),s.LA,len(s.ly));s.MA=np.array([list(s.mats[m])+[0]*(8-len(s.mats[m])) for m in s.mn],np.float32)
class _T:
    def __init__(t,s,M,sc):t.s=s;t.M=M;t.sc=sc
    def __enter__(t):t.o=(t.s.T,t.s.sc);t.s.T=t.s.T@t.M;t.s.sc*=t.sc
    def __exit__(t,*a):t.s.T,t.s.sc=t.o
def fp(a):return a.ctypes.data_as(C.POINTER(C.c_float))
def render(s,W=380,H=640,yaw=.45,cy=1.12,hh=1.3):
    s.pack();o=np.zeros((H,W,3),np.uint8);cam=np.array([yaw,cy,3,hh],np.float32)
    lib.render(o.ctypes.data_as(C.c_void_p),W,H,fp(cam),fp(s.MA),len(BN));return o
