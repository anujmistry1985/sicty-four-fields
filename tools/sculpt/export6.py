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
if __name__=='__main__':
    buf=bytearray();J=dict(mesh=[],rig={})
    def put(a):
        while len(buf)%4:buf.append(0)
        o=len(buf);buf.extend(np.ascontiguousarray(a).tobytes());return o
    for n in FIG:
        m=mesh(n);s=float(np.abs(m['p']).max());k=len(m['p']);J['mesh'].append(dict(name=n,v=k,t=int(m['i'].size),s=s,p=put(np.c_[m['p']/s*32767,np.zeros(k)].astype('<i2')),n=put(np.c_[(m['n']*127).round(),(m['a']*127).round()].clip(-127,127).astype('i1')),b=put(np.c_[m['b'],(m['w']*255).round(),m['m']].clip(0,255).astype('u1')),i=put(m['i'].astype('<u2'))))
    for k,L in {'man':['stand','march','aim','fire','run','chg','cheer','ride','gal','limp','cstamp','cno'],'horse':['hst','hgal','hwalk','hlimp']}.items():
        ix,F=tt.rig(k);ox={};fr=[]
        for c in L:s,n=ix[c];ox[c]=[sum(map(len,fr)),n];fr.append(F[s:s+n])
        F=np.concatenate(fr).astype('<f2');J['rig'][k]=dict(ix=ox,f=len(F),b=F.shape[1],o=put(F))
    h=json.dumps(J).encode();h+=b' '*(-len(h)%4);raw=len(h).to_bytes(4,'little')+h+bytes(buf);z=gzip.compress(raw,9);json.dump({'gzip':base64.b64encode(z).decode()},open('/home/claude/war/troops.json','w'));print(len(raw)//1024,'KB raw',len(z)*4//3//1024,'KB')
