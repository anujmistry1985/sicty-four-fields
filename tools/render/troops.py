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
def spear(k,z0,z1,tassel=True):
    k.lathe((0,0,0),[(.004,z0),(.024,z0+.02),(.022,z1-.30),(.0,z1-.28)],WOOD,21,6,ax=2);k.lathe((0,0,0),[(.0,z1-.32),(.030,z1-.30),(.018,z1-.24),(.052,z1-.16),(.0,z1)],STEEL,21,6,sq=(.35,1),ax=2)
    if tassel:k.lathe((0,0,0),[(.02,z1-.33),(.062,z1-.38),(.05,z1-.46),(.0,z1-.46)],TEAM,21,8,ax=2)
    return k
def footman():
    k=spear(Kit(),-.72,1.88)
    k.lathe((0,0,-.055),[(.0,2.02),(.035,2.00),(.17,1.90),(.36,1.755),(.355,1.745),(.10,1.80),(.0,1.80)],[GOLD,TEAM,TEAM,TEAM,STRAW,STRAW,STRAW],4,18)   # lacquered cone hat
    k.lathe((0,0,-.01),[(.17,1.12),(.205,1.02),(.235,.88),(.27,.70),(.25,.70),(.20,.90)],TEAM,0,14,sq=(1,.82),wav=.05);k.lathe((0,0,-.02),[(.178,1.13),(.192,1.10),(.178,1.06)],GOLD,0,12,sq=(1,.84))
    k.lathe((0,1.20,.165),[(.0,.115),(.06,.10),(.07,.065),(.20,.055),(.27,.02),(.285,.0),(.0,-.005)],[GOLD,GOLD,TEAM,TEAM,STRAW,GOLD,WOOD],2,18,ax=2);return k   # round shield slung on the back
def sage():
    k=Kit();k.lathe((0,0,0),[(.004,-.80),(.022,-.78),(.020,1.62),(.0,1.63)],WOOD,21,6,ax=2);k.lathe((0,0,1.78),[(.0,-.13),(.085,-.08),(.115,.0),(.085,.08),(.0,.13)],GLOW,21,10,ax=2);k.lathe((0,0,1.60),[(.02,-.03),(.085,.0),(.02,.03)],GOLD,21,8,ax=2)
    k.lathe((0,0,.0),[(.165,1.20),(.175,1.02),(.205,.74),(.250,.38),(.285,.10),(.265,.09),(.17,.60)],CREAM,0,18,sq=(1,.95),wav=.07);k.lathe((0,0,0),[(.186,1.16),(.205,1.10),(.194,1.05)],TEAM,0,12,sq=(1,.9))
    k.lathe((0,0,-.03),[(.085,1.58),(.15,1.51),(.235,1.42),(.255,1.32),(.245,1.24),(.225,1.25),(.14,1.40)],TEAM,2,18,sq=(1,.80),wav=.04);k.lathe((0,0,-.03),[(.248,1.265),(.262,1.24),(.246,1.215)],GOLD,2,18,sq=(1,.80),wav=.04);k.sheet([[(x,y,.115+.05*(1.4-y)+.02*np.cos(x*14)) for x in np.linspace(-.17,.17,5)] for y in(1.42,1.1,.75,.42)],TEAM,2)
    k.lathe((0,0,-.05),[(.0,1.97),(.05,1.95),(.30,1.80),(.42,1.745),(.415,1.735),(.10,1.79),(.0,1.80)],[TEAM,TEAM,STRAW,STRAW,STRAW,STRAW,STRAW],4,20);return k
def ruler():
    k=Kit();k.lathe((0,0,0),[(.004,.0),(.03,.02),(.03,.30),(.0,.32)],WOOD,21,6,ax=2);k.lathe((0,0,.33),[(.0,-.03),(.13,-.02),(.13,.02),(.0,.03)],GOLD,21,8,sq=(.4,1),ax=2);k.lathe((0,0,0),[(.0,.36),(.045,.38),(.04,1.10),(.0,1.25)],STEEL,21,6,sq=(.3,1),ax=2)
    k.lathe((0,0,.0),[(.175,1.18),(.195,1.0),(.235,.70),(.295,.34),(.335,.06),(.31,.05),(.18,.60)],TEAM,0,20,sq=(1,.95),wav=.06);k.lathe((0,0,.0),[(.322,.17),(.340,.11),(.350,.045),(.32,.035)],GOLD,0,20,sq=(1,.95),wav=.05);k.lathe((0,0,0),[(.19,1.17),(.215,1.10),(.20,1.03)],GOLD,0,14,sq=(1,.9))
    k.lathe((0,0,-.03),[(.09,1.58),(.16,1.52),(.255,1.43),(.265,1.33),(.24,1.32),(.14,1.42)],GOLD,2,18,sq=(1,.86));k.lathe((0,0,-.05),[(.0,2.16),(.03,2.12),(.05,2.0),(.12,1.94),(.145,1.78),(.13,1.77),(.0,1.85)],GOLD,4,14)
    # the parasol of a king, carried above him
    k.lathe((.0,0,.30),[(.022,.55),(.020,2.95),(.0,2.96)],GOLD,2,6);k.lathe((0,0,.22),[(.0,3.10),(.04,3.06),(.06,2.99),(.30,2.90),(.58,2.70),(.575,2.68),(.28,2.86),(.0,2.93)],[GOLD,GOLD,TEAM,TEAM,TEAM,CREAM,CREAM,CREAM],2,24);k.lathe((0,0,.22),[(.578,2.72),(.592,2.66),(.590,2.55),(.575,2.55),(.575,2.70)],GOLD,2,24,wav=.03);return k
def lancer():
    k=spear(Kit(),-.55,2.0);k.lathe((0,0,-.05),[(.0,2.22),(.02,2.14),(.03,2.02),(.10,1.95),(.155,1.82),(.20,1.755),(.19,1.745),(.0,1.80)],[TEAM,TEAM,GOLD,STEEL,STEEL,GOLD,GOLD,STEEL],4,14);k.lathe((0,0,-.02),[(.14,1.50),(.26,1.42),(.29,1.30),(.20,1.28)],GOLD,2,14,sq=(1,.84))
    G=[]
    for i,(y,z,w) in enumerate(((1.50,.10,.17),(1.38,.17,.24),(1.15,.27,.31),(.90,.42,.37),(.68,.60,.42),(.52,.80,.46))):G.append([(w*t,y-.05*abs(t)**2,z-.10*t*t+.03*np.sin(t*7+i)*i/5) for t in np.linspace(-1,1,9)])
    k.sheet(G,TEAM,2);k.lathe((0,0,-.01),[(.17,1.12),(.21,1.0),(.27,.80),(.25,.80)],TEAM,0,12,sq=(1.1,.85));return k

M=[footman().on(deci([('body1','body')],.85,'foot2')),sage().on(deci([('body1','body')],.5,'sage')),ruler().on(deci([('body1','body')],.6,'ruler')),lancer().on(deci([('body1','body')],.7,'man2')),deci([('horse1','horse')],.85,'horse2')]
clips={'man':['stand','march','aim','fire','run','chg','cheer','ride','gal','limp','cstamp','cno','ctalk'],'horse':['hst','hgal','hwalk','hlimp']}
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
