# Soldiers and horses: one light mesh each, one picture, and only the movements this game uses.
import bpy,sys,json,gzip,base64,numpy as np;sys.path.insert(0,'.');import tt
from PIL import Image
AT=(1536,1024);im=Image.new('RGBA',AT,(128,128,128,128));BOX={'body':(0,0,1024,1024),'pack':(1024,0,256,256),'musket':(1280,0,256,256),'sabre':(1024,256,128,128),'horse':(1024,512,512,512)}
def srgb(x):return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055)
def lin(x):return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
for n,(x,y,w,h) in BOX.items():
    a=np.asarray(Image.open(tt.R+n+'_a.jpg').convert('RGB').resize((w,h),Image.LANCZOS))/255.;m=np.asarray(Image.open(tt.R+n+'_m.jpg').convert('RGB').resize((w,h)))/255.;t=np.asarray(Image.open(tt.R+n+'_n.jpg').convert('RGB').resize((w,h)))[...,2]/255.
    cav=.62+.76*m[...,0];c=srgb(np.clip(lin(a)*cav[...,None],0,1));tn=np.clip((t-.15)/.7,0,1) if n!='pack' else np.full(t.shape,.75);im.paste(Image.fromarray((np.dstack([c,.5+.5*tn])*255).astype('u1'),'RGBA'),(x,y));print(n,'tint share',tn.mean().round(2))
im.save('out/troops.png')
def merge(parts):
    P=[];U=[];B=[];W=[];I=[];o=0
    for n,k in parts:
        m=tt.mesh(n);x,y,w,h=BOX[k];u=m['u'];P.append(m['p']);U.append(np.c_[(x+u[:,0]*w)/AT[0],1-(y+(1-u[:,1])*h)/AT[1]]);B.append(m['b']);W.append(m['w']);I.append(m['i']+o);o+=len(m['p'])
    return [np.concatenate(q) for q in(P,U,B,W,I)]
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
M=[deci([('body1','body'),('musket1','musket'),('pack1','pack')],.29,'foot0'),deci([('body1','body'),('musket1','musket')],.115,'foot1'),deci([('body1','body'),('sabre1','sabre')],.34,'man0'),deci([('body1','body')],.12,'man1'),deci([('horse1','horse')],.34,'horse0'),deci([('horse1','horse')],.13,'horse1')]
clips={'man':['stand','march','aim','fire','run','chg','cheer','ride','gal','limp'],'horse':['hst','hgal','hwalk','hlimp']}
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
h=json.dumps(J).encode();h+=b' '*(-len(h)%4);raw=len(h).to_bytes(4,'little')+h+bytes(buf);z=gzip.compress(raw,9);json.dump({'gzip':base64.b64encode(z).decode()},open('/home/claude/war/troops.json','w'));Image.open('out/troops.png').save('/home/claude/war/troops.webp',quality=82,alpha_quality=80,exact=True,method=6)
import os;print(len(raw)//1024,'KB raw',os.path.getsize('/home/claude/war/troops.json')//1024,'KB',os.path.getsize('/home/claude/war/troops.webp')//1024,'KB webp')
