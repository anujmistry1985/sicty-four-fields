# Figures to light meshes: each part cut to its own number of triangles, tied to the joints, shaded in its folds.
from figures import *
import gzip,base64,bpy
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
sys.path.insert(0,'/home/claude/bl');import tt
lib.verts.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int];lib.grid.argtypes=[C.c_void_p]+[C.c_float]*4+[C.c_int]*3
MA=np.zeros((len(MATS),8),np.float32)
def use(P,ly):
    A=(PR*len(P))(*P);LA=(LY*len(ly))(*[LY(*l) for l in ly]);lib.setup(A,len(P),LA,len(ly));return A,LA
def ev(v,proj):
    v=np.ascontiguousarray(v,np.float32).copy();k=len(v);n=np.zeros((k,3),np.float32);c=np.zeros((k,8),np.float32);b=np.zeros((k,len(BN)),np.float32);lib.verts(v.ctypes.data,k,MA.ctypes.data,n.ctypes.data,c.ctypes.data,len(BN),b.ctypes.data,proj);return v,n,c[:,7]
def tree(n):
    m=tt.mesh(n);D=np.zeros((len(m['p']),24));i=np.arange(len(D));D[i,m['b'][:,0]]+=m['w'];D[i,m['b'][:,1]]+=1-m['w']
    if n=='body0':D[:,0]+=D[:,19]+D[:,20];D[:,19:21]=0
    return cKDTree(m['p']),D
KN_={'man':tree('body0'),'horse':tree('horse0')}
def knn(p,rig):
    T,D=KN_[rig];d,i=T.query(p,k=10);w=1/(d+.012)**2;return (D[i]*w[...,None]).sum(1)/w.sum(1)[:,None]
def bind(p,b,rig):
    if isinstance(b,int):return np.tile([b,b],(len(p),1)),np.ones(len(p))
    if callable(b):return b(p)
    D=knn(p,rig)
    if b=='barrel':D[:,8:]*=.30;D[:,3:8]=0;D[:,0]+=.25
    o=np.argsort(-D,1)[:,:2];a=np.take_along_axis(D,o,1);return o,a[:,0]/(a.sum(1)+1e-9)
def tubes(ps,t):  # straight shafts are drawn, not cut
    V=[];F=[];n=max(3,min(8,t//len(ps)//4))
    for q in ps:
        M=np.linalg.inv(np.r_[np.array(q.M[:]).reshape(3,4),[[0,0,0,1]]]);a=M[:3,3];d=M[:3,:3]@np.array(q.p[:3]);u=d/np.linalg.norm(d);x=np.cross(u,[.3,.9,.2]);x/=np.linalg.norm(x);y=np.cross(u,x);o=len(V)
        V+=[a-u*q.p[3]*.6,a+d+u*q.p[4]*.6]
        for c,r in((a,q.p[3]),(a+d,q.p[4])):V+=[c+(x*np.cos(i/n*6.28318)+y*np.sin(i/n*6.28318))*r for i in range(n)]
        for i in range(n):j=(i+1)%n;A,B,C_,D=o+2+i,o+2+j,o+2+n+i,o+2+n+j;F+=[(A,B,C_),(B,D,C_),(o,B,A),(o+1,C_,D)]
    return np.array(V),np.array(F)
def deci(v,fa,t):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('a');me.from_pydata(v.tolist(),[],fa.tolist());o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    d=o.modifiers.new('d','DECIMATE');d.ratio=t/len(fa);bpy.ops.object.modifier_apply(modifier='d');me=o.data;me.calc_loop_triangles();return np.array([q.co[:] for q in me.vertices]),np.array([q.vertices[:] for q in me.loop_triangles])
def mesh(name,scale=1):
    f=FIG[name]();rig='horse' if name=='horse' else 'man';P=f.s.pr;out=[];off=0;body=[g['l'] for g in f.G if g['b']!=21]
    for g in f.G:
        Q=[];q0=[q for q in P if q.layer==g['l']]
        for q in q0:c=PR.from_buffer_copy(q);c.layer=0;Q.append(c)
        ps=[q for q in Q if q.op==0];lo=np.min([np.array(q.bc[:])-q.br for q in ps],0)-.03;hi=np.max([np.array(q.bc[:])+q.br for q in ps],0)+.03;ext=hi-lo;h=max(.004,min(.010,ext.max()/170));n=[int(e/h)+2 for e in ext];G=np.zeros(n,np.float32);keep=use(Q,[f.s.ly[g['l']]]);lib.grid(G.ctypes.data,*[float(x) for x in lo],h,*n)
        if G.min()>=0:print('empty',name,g['l']);continue
        v,fa,_,_=marching_cubes(G,0);v=v*h+lo;t=int(g['t']*scale)
        if all(q.type==1 for q in ps) and len(ps)<=4 and t<=130 and all(q.op==0 for q in Q):v,fa=tubes(ps,t)
        elif len(fa)>t:v,fa=deci(v,fa,t)
        if len(fa)>t*1.25+4:print('  over',name,g['mat'],f.s.ln and [k for k,x in f.s.ln.items() if x==g['l']],t,len(fa))
        v,no,_=ev(v,1 if t>40 else 0);a,b,c=v[fa[:,0]],v[fa[:,1]],v[fa[:,2]]
        if ((np.cross(b-a,c-a)*(no[fa[:,0]]+no[fa[:,1]]+no[fa[:,2]])).sum(1)<0).mean()>.5:fa=fa[:,::-1].copy()
        # shade: against everything he wears; what is in his hand stands in its own space
        S_=[q for q in P if q.layer in body] if g['b']!=21 else q0;keep=use(S_,f.s.ly);_,_,ao=ev(v,0);bi,w=bind(v,g['b'],rig);out.append(dict(p=v,n=no,b=np.asarray(bi),w=np.asarray(w,float),m=np.full(len(v),MATS.index(g['mat'])),a=ao,i=fa+off));off+=len(v)
    m={k:np.concatenate([o[k] for o in out]) for k in out[0]};print(name,'verts',len(m['p']),'tris',len(m['i']),flush=True);m['name']=name;return m
# ---- the same men as seen from high above: a few flat faces each
class Far:
    def __init__(f):f.o=[];f.k=0
    def add(f,V,N,I,mat,b0,b1=None,w=1.):n=len(V);f.o.append(dict(p=np.array(V,float),n=np.array(N,float),b=np.tile([b0,b0 if b1 is None else b1],(n,1)),w=np.full(n,w) if np.isscalar(w) else np.array(w),m=np.full(n,MATS.index(mat)),a=np.ones(n),i=np.array(I)+f.k));f.k+=n
    def rod(f,P,Q,r,R,n,mat,b0,b1=None,w=1.,sq=1.,cap=(0,1)):
        P,Q=np.array(P,float),np.array(Q,float);u=(Q-P)/np.linalg.norm(Q-P);x=np.array([1.,0,0]) if abs(u[0])<.9 else np.array([0,0,1.]);x-=u*(x@u);x/=np.linalg.norm(x);y=np.cross(u,x);V=[];N=[];I=[];W=[]
        for j,(c,q) in enumerate(((P,r),(Q,R))):
            for i in range(n):t=(i+.5)/n*6.28318;d=x*np.cos(t)+y*np.sin(t)*sq;V.append(c+d*q);e=x*np.cos(t)*sq+y*np.sin(t);N.append(e/np.linalg.norm(e));W.append(w if np.isscalar(w) else w[j])
        for i in range(n):j=(i+1)%n;I+=[(i,j,n+i),(j,n+j,n+i)]
        for e,c,o,s_ in((0,P,0,-1),(1,Q,n,1)):
            if cap[e]:
                k=len(V)
                for i in range(n):V.append(V[o+i]);N.append(u*s_);W.append(W[o+i])
                I+=[(k,k+i,k+i+1) if s_>0 else (k,k+i+1,k+i) for i in range(1,n-1)]
        f.add(V,N,I,mat,b0,b1,W)
    def done(f,name):m={k:np.concatenate([o[k] for o in f.o]) for k in f.o[0]};m['name']=name;print(name,len(m['p']),len(m['i']));return m
def man(f,cloth='cloth',lo=.62,r=.27,legs='skin',top=.20,n=5,hair='hair'):
    f.rod((0,lo,0),(0,1.52,-.02),r,top,n,cloth,2,0,(.0,1.),sq=.8);f.rod((0,1.52,-.04),(0,1.92,-.05),.10,.115,4,hair,4)
    if legs:
        for x,b in((-.16,10),(.16,17)):f.rod((x,0,0),(x*.9,lo+.05,0),.075,.10,3,legs,b,cap=(0,0))
def plate(f,want,r,n,mat,off=.10,bone=7,el=1.):
    F=pose21()[bone][:3,:3];U,_,V=np.linalg.svd(F);R=(U@V).T;q=R@np.array(want,float);q/=np.linalg.norm(q);u=R@np.array([0,1,0.]);u-=q*(u@q);u/=np.linalg.norm(u);x=np.cross(u,q);c=np.array([-.40,1.14,-.11])+q*off;P=[c+q*.06]+[c+(x*np.cos((i+.5)/n*6.28318)+u*np.sin((i+.5)/n*6.28318)*el)*r for i in range(n)]
    f.add(P,[q]*(n+1),[(0,i+1,(i+1)%n+1) for i in range(n)],mat,bone);f.add(P,[-q]*(n+1),[(0,(i+1)%n+1,i+1) for i in range(n)],mat,bone)
def fars():
    f=Far();man(f,r=.35,top=.27);f.rod((0,0,-.7),(0,0,1.9),.030,.030,3,'steel',21,cap=(0,0));plate(f,(-.3,.35,-.9),.34,6,'cloth');yield f.done('footF')
    f=Far();man(f,'accent',.04,.40,None,.18,6);f.rod((0,-.10,-.95),(0,.12,.05),.030,.034,3,'wood',21,cap=(0,0));f.rod((0,.12,.05),(0,-.10,1.1),.034,.030,3,'wood',21,cap=(0,0));yield f.done('archerF')
    f=Far();man(f,'steel',.50,.33,'steel',.27,6);f.rod((0,0,-.7),(0,0,1.0),.035,.035,3,'wood',21,cap=(0,0));f.rod((0,0,.75),(0,0,1.2),.14,.10,4,'steel',21);plate(f,(-.28,.12,-.95),.42,6,'accent',.14,7,1.5);yield f.done('guardF')
    f=Far();man(f,'steel',.78,.25,'cloth',.24,5);f.rod((0,0,-.6),(0,0,2.5),.034,.024,3,'steel',21,cap=(0,0));f.rod((0,.0,1.75),(0,.42,1.75),.11,.01,3,'accent',21);yield f.done('riderF')
    f=Far();f.rod((0,1.22,-.80),(0,1.22,.90),.30,.34,6,'accent',0,cap=(1,1),sq=1.25);f.rod((0,1.25,.88),(0,1.22,1.05),.30,.20,5,'coat',1);f.rod((0,1.35,-.70),(0,1.98,-1.02),.20,.13,4,'coat',3,cap=(0,1));f.rod((0,1.95,-.98),(0,1.62,-1.50),.13,.06,4,'coat',5);f.rod((0,1.45,1.0),(0,.55,1.12),.08,.05,3,'mane',6,cap=(0,0))
    for x in(-1,1):
        for b,y,z in((9 if x<0 else 17,1.0,-.52),(13 if x<0 else 21,1.0,.76)):f.rod((x*.15,0,z),(x*.16,y,z),.055,.10,3,'coat',b,cap=(0,0))
    yield f.done('horseF')
    f=Far();man(f,'cloth',.50,.36,'skin',.27,4);f.o.pop();f.o.pop();f.k=sum(len(o['p']) for o in f.o);f.rod((0,0,0),(0,.6,0),.13,.16,3,'skin',0,cap=(0,0));f.rod((0,0,-.6),(0,0,1.9),.036,.036,3,'steel',21,cap=(0,0));yield f.done('low')
NEAR=dict(foot=.46,archer=.42,rider=.42,guard=.36,queen=.55,ruler=.8,horse=.40)
if __name__=='__main__':
    buf=bytearray();J=dict(mesh=[],rig={})
    def put(a):
        while len(buf)%4:buf.append(0)
        o=len(buf);buf.extend(np.ascontiguousarray(a).tobytes());return o
    ms=[mesh(n,k) for n,k in NEAR.items()]+list(fars())
    for m in ms:
        n=m['name'];s=float(np.abs(m['p']).max());k=len(m['p']);J['mesh'].append(dict(name=n,v=k,t=int(m['i'].size),s=s,p=put(np.c_[m['p']/s*32767,np.zeros(k)].astype('<i2')),n=put(np.c_[(m['n']*127).round(),(m['a']*127).round()].clip(-127,127).astype('i1')),b=put(np.c_[m['b'],(m['w']*255).round(),m['m']].clip(0,255).astype('u1')),i=put(m['i'].astype('<u2'))))
    for k,L in {'man':['stand','march','aim','fire','run','chg','cheer','ride','gal','limp','cstamp','cno'],'horse':['hst','hgal','hwalk','hlimp']}.items():
        ix,F=tt.rig(k);ox={};fr=[]
        for c in L:s,n=ix[c];ox[c]=[sum(map(len,fr)),n];fr.append(F[s:s+n])
        F=np.concatenate(fr).astype('<f2');J['rig'][k]=dict(ix=ox,f=len(F),b=F.shape[1],o=put(F))
    h=json.dumps(J).encode();h+=b' '*(-len(h)%4);raw=len(h).to_bytes(4,'little')+h+bytes(buf);z=gzip.compress(raw,9);json.dump({'gzip':base64.b64encode(z).decode()},open('/home/claude/war/troops.json','w'));print(len(raw)//1024,'KB raw',len(z)*4//3//1024,'KB')
