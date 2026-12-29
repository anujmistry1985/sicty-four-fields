# Soldiers and horses: one light mesh each, one picture, and only the movements this game uses.
import bpy,sys,json,gzip,base64,numpy as np;sys.path.insert(0,'.');import tt
from PIL import Image
AT=(1536,1024);im=Image.new('RGBA',AT,(128,128,128,128));BOX={'body':(0,0,1024,1024),'pack':(1024,0,256,256),'musket':(1280,0,256,256),'sabre':(1024,256,128,128),'horse':(1024,512,512,512)}
def srgb(x):return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055)
def lin(x):return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
for n,(x,y,w,h) in BOX.items():
    a=np.asarray(Image.open(tt.R+n+'_a.jpg').convert('RGB').resize((w,h),Image.LANCZOS))/255.;m=np.asarray(Image.open(tt.R+n+'_m.jpg').convert('RGB').resize((w,h)))/255.;t=np.asarray(Image.open(tt.R+n+'_n.jpg').convert('RGB').resize((w,h)))[...,2]/255.
    cav=.62+.76*m[...,0];c=srgb(np.clip(lin(a)*cav[...,None],0,1));tn=np.clip((t-.15)/.7,0,1) if n!='pack' else np.full(t.shape,.75);im.paste(Image.fromarray((np.dstack([c,.5+.5*tn])*255).astype('u1'),'RGBA'),(x,y));print(n,'tint share',tn.mean().round(2))
for (x,c,a) in((1160,(150,104,62),128),(1224,(205,210,218),128),(1288,(214,160,70),128),(1352,(168,168,168),255)):im.paste((*c,a),(x,272,x+56,328))
im.save('out/troops.png')
def merge(parts):
    P=[];U=[];B=[];W=[];I=[];o=0
    for n,k in parts:
        m=tt.mesh(n);x,y,w,h=BOX[k];u=m['u'];P.append(m['p']);U.append(np.c_[(x+u[:,0]*w)/AT[0],1-(y+(1-u[:,1])*h)/AT[1]]);B.append(m['b']);W.append(m['w']);I.append(m['i']+o);o+=len(m['p'])
    P,U,B,W,I=[np.concatenate(q) for q in(P,U,B,W,I)]
    if parts[0][0]=='body1':  # a larger head, so that faces and hats read from above
        w=(B[:,0]==4)*W+(B[:,1]==4)*(1-W);c=np.array([0,1.50,-.05]);P=c+(P-c)*(1+.36*w[:,None])
    return P,U,B,W,I
SW=lambda x:((x+28)/AT[0],1-300/AT[1])
def pike(m):  # a pike with a pennant in place of the musket, held by the same hand
    P=[];U=[];N=[];I=[];wood,steel,gold,team=[SW(x) for x in(1160,1224,1288,1352)]
    def tube(z0,z1,r0,r1,u,n=7):
        o=len(P)
        for z,r in((z0,r0),(z1,r1)):
            for k in range(n):a=k*6.28318/n;P.append((np.cos(a)*r,np.sin(a)*r,z));N.append((np.cos(a),np.sin(a),0));U.append(u)
        for k in range(n):q=(k+1)%n;I.extend([(o+k,o+q,o+n+k),(o+q,o+n+q,o+n+k)])
    tube(-.80,1.92,.030,.026,wood);tube(1.88,1.96,.055,.055,gold);tube(1.94,2.06,.030,.030,steel);o=len(P)
    for sg in(1,-1):
        for p in((0,0,2.0),(0,.085,2.13),(0,0,2.46),(0,-.085,2.13)):P.append((.012*sg*(p[2]<2.4),p[1],p[2]));N.append((sg,0,.2));U.append(steel)
    I+=[(o,o+1,o+2),(o,o+2,o+3),(o+4,o+6,o+5),(o+4,o+7,o+6)]
    F=[(.03,1.86),(.42,1.80),(.78,1.60),(.40,1.52),(.03,1.38)]
    for sg in(1,-1):
        o=len(P)
        for j,(y,z) in enumerate(F):P.append((.010*sg+[0,.05,-.03,.05,0][j],y,z));N.append((sg,0,0));U.append(team)
        for t in((0,4,3),(0,3,1),(1,3,2)):I.append(tuple(o+k for k in(t if sg>0 else t[::-1])))
    P,N,U,I=[np.array(q,float) for q in(P,N,U,I)];I=I.astype(int);c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);f=(c*N[I].mean(1)).sum(1)<0;I[f]=I[f][:,::-1];n=len(m['p']);k=len(P)
    return dict(name=m['name'],p=np.r_[m['p'],P],n=np.r_[m['n'],N/np.linalg.norm(N,axis=1)[:,None]],u=np.r_[m['u'],U],b=np.r_[m['b'],np.full((k,2),21,'u1')],w=np.r_[m['w'],np.ones(k)],i=np.r_[m['i'],I.ravel()+n])
def deci(parts,ratio,name):
    P,U,B,W,I=merge(parts);bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('a');me.from_pydata(P.tolist(),[],I.tolist());uv=me.uv_layers.new(name='u');li=np.array([l.vertex_index for l in me.loops]);uv.data.foreach_set('uv',U[li].astype('f').ravel());nb=int(B.max())+1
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
M=[pike(deci([('body1','body'),('pack1','pack')],.85,'foot2')),deci([('body1','body'),('sabre1','sabre')],.85,'man2'),deci([('horse1','horse')],.85,'horse2')]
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
h=json.dumps(J).encode();h+=b' '*(-len(h)%4);raw=len(h).to_bytes(4,'little')+h+bytes(buf);z=gzip.compress(raw,9);json.dump({'gzip':base64.b64encode(z).decode()},open('/home/claude/dio/troops.json','w'));Image.open('out/troops.png').save('/home/claude/dio/troops.webp',quality=84,alpha_quality=80,exact=True,method=6)
import os;print(len(raw)//1024,'KB raw',os.path.getsize('/home/claude/dio/troops.json')//1024,'KB',os.path.getsize('/home/claude/dio/troops.webp')//1024,'KB webp')
