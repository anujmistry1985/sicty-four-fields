# Soldiers and horses: one light mesh each, one picture, and only the movements this game uses.
import bpy,sys,json,gzip,base64,numpy as np;sys.path.insert(0,'.');import tt
from PIL import Image
AT=(1536,1024);im=Image.new('RGBA',AT,(128,128,128,128));BOX={'body':(0,0,1024,1024),'pack':(1024,0,256,256),'musket':(1280,0,256,256),'sabre':(1024,256,128,128),'horse':(1024,512,512,512)}
def srgb(x):return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055)
def lin(x):return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
for n,(x,y,w,h) in BOX.items():
    a=np.asarray(Image.open(tt.R+n+'_a.jpg').convert('RGB').resize((w,h),Image.LANCZOS))/255.;m=np.asarray(Image.open(tt.R+n+'_m.jpg').convert('RGB').resize((w,h)))/255.;t=np.asarray(Image.open(tt.R+n+'_n.jpg').convert('RGB').resize((w,h)))[...,2]/255.
    cav=.62+.76*m[...,0];c=srgb(np.clip(lin(a)*cav[...,None],0,1));tn=np.clip((t-.15)/.7,0,1) if n!='pack' else np.full(t.shape,.75);im.paste(Image.fromarray((np.dstack([c,.5+.5*tn])*255).astype('u1'),'RGBA'),(x,y));print(n,'tint share',tn.mean().round(2))
q=np.asarray(im).astype(float);bx=q[:1024,:1024];c=bx[...,:3]/255;sat=c.max(2)-c.min(2);lum=c.mean(2);w=np.clip((lum-.38)/.2,0,1)*np.clip((.22-sat)/.1,0,1)*np.clip((200-bx[...,3])/60,0,1);bx[...,:3]*=(1-w[...,None])+w[...,None]*np.array([.52,.43,.33]);im=Image.fromarray(q.clip(0,255).astype('u1'),'RGBA')
rg=np.random.default_rng(4);u,v=np.meshgrid(np.arange(128),np.arange(128));n1=rg.normal(0,1,(128,128));from scipy.ndimage import gaussian_filter as Gf
st=Gf(n1,(9,.6));st/=np.abs(st).max();wv=.5+.5*np.sin(u*1.57)*np.sin(v*1.57);bl=Gf(n1,6);bl/=np.abs(bl).max();sp=Gf(n1,1.2);sp/=np.abs(sp).max()
def tile(k,col,a,m):
    t=np.clip(np.array(col)[None,None]*(m[...,None]),0,255);x,y=1152+(k%3)*128,256+(k//3)*128;im.paste(Image.fromarray(np.dstack([t,np.full((128,128),a)]).astype('u1'),'RGBA'),(x,y))
tile(0,(196,164,108),128,.80+.45*st+.10*np.sin(v*.6));tile(1,(120,84,54),128,.85+.5*st);tile(2,(186,186,186),255,.80+.16*wv+.22*bl+.12*st)
tile(3,(208,160,76),128,.85+.3*sp+.2*bl);tile(4,(206,192,160),128,.80+.12*wv+.25*bl+.2*st);tile(5,(178,184,190),128,.9+.25*sp)
im.paste((150,255,235,20),(1152,256,1160,264))
im.save('out/troops.png')
def merge(parts):
    P=[];U=[];B=[];W=[];I=[];o=0
    for n,k in parts:
        m=tt.mesh(n);x,y,w,h=BOX[k];u=m['u'];P.append(m['p']);U.append(np.c_[(x+u[:,0]*w)/AT[0],1-(y+(1-u[:,1])*h)/AT[1]]);B.append(m['b']);W.append(m['w']);I.append(m['i']+o);o+=len(m['p'])
    P,U,B,W,I=[np.concatenate(q) for q in(P,U,B,W,I)]
    if parts[0][0]=='body1':
        h=(B[:,0]==4)&(P[:,1]>1.795);I=I[~h[I].all(1)] if I.ndim==2 else I.reshape(-1,3)[~h[I.reshape(-1,3)].all(1)]
        w=(B[:,0]==4)*W+(B[:,1]==4)*(1-W);c=np.array([0,1.50,-.05]);P=c+(P-c)*(1+.10*w[:,None])
    return P,U,B,W,I
def deci(parts,ratio,name):
    P,U,B,W,I=merge(parts);bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('a');I=np.asarray(I).reshape(-1,3);me.from_pydata(P.tolist(),[],I.tolist());uv=me.uv_layers.new(name='u');li=np.array([l.vertex_index for l in me.loops]);uv.data.foreach_set('uv',U[li].astype('f').ravel());nb=int(B.max())+1
    o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);D=np.zeros((len(P),nb));D[np.arange(len(P)),B[:,0]]+=W;D[np.arange(len(P)),B[:,1]]+=1-W
    for b in range(nb):
        g=o.vertex_groups.new(name=str(b))
        for v in np.nonzero(D[:,b]>.01)[0]:g.add([int(v)],float(D[v,b]),'REPLACE')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0004);bpy.ops.object.mode_set(mode='OBJECT')
    d=o.modifiers.new('d','DECIMATE');d.ratio=ratio;bpy.ops.object.modifier_apply(modifier='d');me=o.data;me.calc_loop_triangles();key={};V=[]
    for t in me.loop_triangles:
        for l in t.loops:
            v=me.loops[l].vertex_index;q=me.uv_layers[0].data[l].uv;k=(v,round(q[0],4),round(q[1],4))
            if k not in key:key[k]=len(key)
            V.append(key[k])
    n=len(key);p=np.zeros((n,3));u=np.zeros((n,2));nr=np.zeros((n,3));bi=np.zeros((n,2),'u1');bw=np.zeros(n)
    for (v,a,b),i in key.items():
        q=me.vertices[v];p[i]=q.co;nr[i]=q.normal;u[i]=a,b;g=sorted(((x.weight,x.group) for x in q.groups),reverse=True)[:2]
        if not g:g=[(1,0)]
        if len(g)<2:g.append((0,g[0][1]))
        s=g[0][0]+g[1][0] or 1;bi[i]=[int(o.vertex_groups[x[1]].name) for x in g];bw[i]=g[0][0]/s
    print(name,'verts',n,'tris',len(V)//3,flush=True);return dict(name=name,p=p,n=nr,u=u,b=bi,w=bw,i=np.array(V))
STRAW,WOOD,TEAM,GOLD,CREAM,STEEL,GLOW=0,1,2,3,4,5,6
class Kit:
    """parts added to a man: each one belongs to a joint"""
    def __init__(s):s.P=[];s.N=[];s.U=[];s.B=[];s.I=[]
    def uv(s,k,a,b):
        if k==GLOW:return (1156/AT[0],1-260/AT[1])
        x,y=1152+(k%3)*128+6,256+(k//3)*128+6;return ((x+(a%1)*116)/AT[0],1-(y+(b%1.0001)*116)/AT[1])
    def lathe(s,c,pts,k,b,n=14,sq=(1,1),ax=1,b2=None,wav=0):
        o=len(s.P);m=len(pts);k=[k]*m if isinstance(k,int) else k;pts=np.array(pts,float);d=np.gradient(pts,axis=0);dh=[q for q in np.diff(pts[:,1]) if abs(q)>1e-4];sg=-1 if dh and dh[0]<0 else 1
        for i,(r,h) in enumerate(pts):
            nr,nh=d[i][1]*sg,-d[i][0]*sg;l=np.hypot(nr,nh) or 1
            for j in range(n+1):
                t=j/n*6.28318;w=1+wav*np.sin(t*7)*(i/m);x,z=np.cos(t)*r*sq[0]*w,np.sin(t)*r*sq[1]*w;nx,nz=np.cos(t)*nr/l,np.sin(t)*nr/l;p=(x,h,z) if ax==1 else (x,z,h);q=(nx,nh/l,nz) if ax==1 else (nx,nz,nh/l)
                s.P.append(np.add(c,p));s.N.append(q);s.U.append(s.uv(k[i],j/n*.98+.01,.02+.96*i/max(1,m-1)));s.B.append(b if b2 is None or i<m//2 else b2)
        for i in range(m-1):
            for j in range(n):a=o+i*(n+1)+j;s.I+=[(a,a+1,a+n+1),(a+1,a+n+2,a+n+1)]
        return s
    def sheet(s,G,k,b):  # a hanging cloth: rows of points, seen from both sides
        R=len(G);Cn=len(G[0])
        for sg in(1,-1):
            o=len(s.P)
            for i,r in enumerate(G):
                for j,p in enumerate(r):
                    a=np.subtract(G[min(R-1,i+1)][j],G[max(0,i-1)][j]);c=np.subtract(r[min(Cn-1,j+1)],r[max(0,j-1)]);n=np.cross(a,c);n=n/(np.linalg.norm(n) or 1)*sg;s.P.append(np.add(p,n*.008));s.N.append(n);s.U.append(s.uv(k,.02+.96*j/(Cn-1),.02+.96*i/(R-1)));s.B.append(b)
            for i in range(R-1):
                for j in range(Cn-1):a=o+i*Cn+j;s.I+=[(a,a+1,a+Cn),(a+1,a+Cn+1,a+Cn)]
        return s
    def on(s,m):
        P,N,U=[np.array(q,float) for q in(s.P,s.N,s.U)];I=np.array(s.I);c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);f=(c*N[I].mean(1)).sum(1)<0;I[f]=I[f][:,::-1];n=len(m['p']);k=len(P);B=np.array(s.B)
        print(m['name'],'with kit',n+k,len(m['i'])//3+len(I));return dict(name=m['name'],p=np.r_[m['p'],P],n=np.r_[m['n'],N],u=np.r_[m['u'],U],b=np.r_[m['b'],np.c_[B,B].astype('u1')],w=np.r_[m['w'],np.ones(k)],i=np.r_[m['i'],I.ravel()+n])
# whole battalions: every man light enough to stand among hundreds
def spear(k,z0,z1,n=4,tassel=True):
    k.lathe((0,0,0),[(.034,z0),(.030,z1-.26)],WOOD,21,n,ax=2);k.lathe((0,0,0),[(.0,z1-.30),(.075,z1-.17),(.0,z1)],STEEL,21,4,sq=(.45,1),ax=2)
    if tassel:k.lathe((0,0,0),[(.03,z1-.30),(.085,z1-.40),(.0,z1-.52)],TEAM,21,4,ax=2)
    return k
def tunic(k,n,lo=.68,r=.29,c=0):k.lathe((0,0,-.01),[(.18,1.14),(.215,1.0),(r,lo),(r*.8,lo+.02)],TEAM,c,n,sq=(1,.84));return k
def conehat(k,n):k.lathe((0,0,-.055),[(.0,2.03),(.17,1.91),(.385,1.745),(.10,1.79)],[GOLD,TEAM,TEAM,STRAW],4,n);return k
def footman(n=9):
    k=tunic(conehat(spear(Kit(),-.70,2.05),n),n-1);k.lathe((0,1.20,.165),[(.0,.12),(.08,.07),(.29,.0),(.0,-.02)],[GOLD,GOLD,TEAM,WOOD],2,n,ax=2);return k
def footlow():
    k=Kit();k.lathe((0,0,0),[(.034,-.6),(.0,2.0)],WOOD,21,3,ax=2);k.lathe((0,0,-.055),[(.0,2.03),(.39,1.74),(.0,1.80)],[TEAM,TEAM,STRAW],4,6);k.lathe((0,0,-.01),[(.19,1.14),(.29,.68)],TEAM,0,5,sq=(1,.84));return k
def archer(n=9):
    k=Kit();z=np.linspace(-.62,1.02,9);G=[[(-.018,.30*(1-((q-.20)/.82)**2)-.02,q),(.018,.30*(1-((q-.20)/.82)**2)+.03,q)] for q in z];k.sheet(G,WOOD,21);k.sheet([[(-.006,-.02,-.62),(.006,-.02,-.62)],[(-.006,-.02,1.02),(.006,-.02,1.02)]],CREAM,21)
    k.lathe((0,0,-.05),[(.0,1.99),(.10,1.92),(.30,1.79),(.43,1.735),(.10,1.78)],[TEAM,TEAM,STRAW,TEAM,STRAW],4,n);tunic(k,n-1,.42,.30)
    k.lathe((.10,1.02,.20),[(.075,-.22),(.085,.36),(.0,.36)],[WOOD,WOOD,WOOD],2,6);k.lathe((.10,1.40,.20),[(.05,.0),(.075,.20),(.0,.24)],CREAM,2,5);return k
def guard(n=9):
    k=Kit();k.lathe((0,0,0),[(.036,-.80),(.034,1.45)],WOOD,21,4,ax=2);k.sheet([[(0,-.02,1.35),(0,.10,1.35)],[(0,-.03,1.65),(0,.24,1.62)],[(0,.02,2.0),(0,.20,1.95)],[(0,.14,2.16),(0,.18,2.16)]],STEEL,21);k.lathe((0,0,0),[(.03,1.36),(.08,1.28),(.0,1.18)],TEAM,21,4,ax=2)
    k.lathe((0,0,-.05),[(.0,2.30),(.045,2.10),(.13,1.93),(.215,1.76),(.0,1.80)],[TEAM,GOLD,GOLD,GOLD,GOLD],4,n);k.lathe((0,0,-.02),[(.14,1.50),(.29,1.40),(.27,1.24)],GOLD,2,n-1,sq=(1,.84));tunic(k,n-1,.50,.30)
    k.sheet([[(w*t,y-.04*t*t,q-.06*t*t) for t in(-1,-.33,.33,1)] for y,q,w in((1.46,.12,.17),(1.05,.24,.30),(.45,.34,.38))],TEAM,2);return k
def lancer(n=9):
    k=spear(Kit(),-.55,2.15);k.lathe((0,0,-.05),[(.0,2.28),(.04,2.06),(.15,1.84),(.21,1.75),(.0,1.80)],[TEAM,TEAM,STEEL,GOLD,STEEL],4,n);k.lathe((0,0,-.02),[(.14,1.50),(.28,1.40),(.24,1.28)],GOLD,2,n-1,sq=(1,.84))
    k.sheet([[(w*t,y-.05*t*t,q-.10*t*t) for t in(-1,-.5,0,.5,1)] for y,q,w in((1.50,.10,.17),(1.15,.27,.31),(.80,.50,.40),(.52,.80,.46))],TEAM,2);return tunic(k,n-2,.80,.27)
def ruler():
    k=Kit();k.lathe((0,0,0),[(.03,.0),(.03,.30)],WOOD,21,5,ax=2);k.lathe((0,0,0),[(.045,.34),(.04,1.10),(.0,1.25)],STEEL,21,4,sq=(.3,1),ax=2)
    k.lathe((0,0,.0),[(.175,1.18),(.195,1.0),(.235,.70),(.295,.34),(.335,.06),(.31,.05)],TEAM,0,16,sq=(1,.95),wav=.06);k.lathe((0,0,.0),[(.322,.17),(.350,.045),(.32,.035)],GOLD,0,16,sq=(1,.95),wav=.05)
    k.lathe((0,0,-.03),[(.09,1.58),(.255,1.43),(.24,1.32)],GOLD,2,14,sq=(1,.86));k.lathe((0,0,-.05),[(.0,2.16),(.05,2.0),(.12,1.94),(.145,1.78),(.0,1.85)],GOLD,4,12)
    k.lathe((.0,0,.30),[(.026,.55),(.024,2.95)],GOLD,2,5);k.lathe((0,0,.22),[(.0,3.12),(.06,2.99),(.34,2.90),(.66,2.68),(.28,2.86)],[GOLD,GOLD,TEAM,TEAM,CREAM],2,20);k.lathe((0,0,.22),[(.66,2.72),(.675,2.64),(.670,2.52)],GOLD,2,20,wav=.03);return k
B1=[('body1','body')]
M=[footman().on(deci(B1,.155,'foot')),footlow().on(deci(B1,.052,'low')),archer().on(deci(B1,.155,'archer')),guard().on(deci(B1,.155,'guard')),lancer().on(deci(B1,.13,'rider')),ruler().on(deci(B1,.45,'ruler')),deci([('horse1','horse')],.22,'horse')]
clips={'man':['stand','march','aim','fire','run','chg','cheer','ride','gal','limp','cstamp','cno'],'horse':['hst','hgal','hwalk','hlimp']}
buf=bytearray();J=dict(mesh=[],rig={})
def put(a):
    while len(buf)%4:buf.append(0)
    o=len(buf);buf.extend(np.ascontiguousarray(a).tobytes());return o
for m in M:
    s=float(np.abs(m['p']).max());J['mesh'].append(dict(name=m['name'],v=len(m['p']),t=len(m['i']),s=s,p=put(np.c_[m['p']/s*32767,np.zeros(len(m['p']))].astype('<i2')),n=put(np.c_[m['n']*127,np.zeros(len(m['p']))].astype('i1')),u=put(np.clip(m['u']*65535,0,65535).astype('<u2')),b=put(np.c_[m['b'],(m['w']*255).round(),np.zeros(len(m['p']))].astype('u1')),i=put(m['i'].astype('<u2'))))
for k,L in clips.items():
    ix,F=tt.rig(k);ox={};fr=[]
    for c in L:s,n=ix[c];ox[c]=[sum(map(len,fr)),n];fr.append(F[s:s+n])
    F=np.concatenate(fr).astype('<f2');J['rig'][k]=dict(ix=ox,f=len(F),b=F.shape[1],o=put(F))
h=json.dumps(J).encode();h+=b' '*(-len(h)%4);raw=len(h).to_bytes(4,'little')+h+bytes(buf);z=gzip.compress(raw,9);json.dump({'gzip':base64.b64encode(z).decode()},open('/home/claude/war/troops.json','w'));Image.open('out/troops.png').save('/home/claude/war/troops.webp',quality=84,alpha_quality=80,exact=True,method=6)
import os;print(len(raw)//1024,'KB raw',os.path.getsize('/home/claude/war/troops.json')//1024,'KB',os.path.getsize('/home/claude/war/troops.webp')//1024,'KB webp')
