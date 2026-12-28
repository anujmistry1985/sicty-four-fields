# Trees, bushes and hedges seen from the eagle's height (elevation 50 degrees): colour under an even sky, and a smooth normal for relighting.
import bpy,sys,numpy as np;from PIL import Image
from mathutils import Vector
N=320;EL=np.radians(50);R=np.random.default_rng(5);SP=int(sys.argv[1])
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;b=t.nodes['Background'];g=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=-1;r.inputs[3].default_value=.15;r.inputs[4].default_value=1.7;t.links.new(g.outputs['Generated'],s.inputs[0]);t.links.new(s.outputs[2],r.inputs[0]);t.links.new(r.outputs[0],b.inputs[1]);b.inputs[0].default_value=(1,1,1,1)
    S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=False;S.cycles.max_bounces=5;S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=N;S.view_settings.view_transform='Raw';S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGBA';return S
def mat(emit=False):
    m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='N' if emit else 'C'
    if emit:e=t.nodes.new('ShaderNodeEmission');t.links.new(a.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0])
    else:B=t.nodes['Principled BSDF'];t.links.new(a.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.8;B.inputs['Specular IOR Level'].default_value=.2
    return m
def obj(V,F,C,Nr,m):
    me=bpy.data.meshes.new('o');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());k=F.shape[1];me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype='i'));me.update()
    for n,c in(('C',C),('N',Nr)):a=me.color_attributes.new(n,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel())
    me.materials.append(m);o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o)
def leaf(P,Nr,L,col,m,asp=.55):
    n=len(P);d=Nr+R.normal(0,.55,(n,3));d/=np.linalg.norm(d,axis=1)[:,None];a=np.cross(d,R.normal(0,1,(n,3)));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(d,a);L=(L*R.uniform(.7,1.3,n))[:,None];V=np.stack([P-a*L*.5,P+b*L*asp*.5+d*L*.05,P+a*L*.5,P-b*L*asp*.5+d*L*.05],1).reshape(-1,3);F=np.arange(4*n).reshape(-1,4);obj(V,F,np.repeat(col,4,0),np.repeat(Nr,4,0),m)
def limb(a,b,r0,r1,m,c=(.11,.085,.065),k=7,seg=5,wob=.06):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;u=np.cross(d,[.3,.5,.1]);u/=np.linalg.norm(u);v=np.cross(d,u);V=[];Q=[]
    for s in range(seg+1):
        t=s/seg;p=a+d*L*t+(R.normal(0,wob*L*.3,3) if 0<s<seg else 0);r=r0+(r1-r0)*t
        for i in range(k):q=i/k*6.283;o=u*np.cos(q)+v*np.sin(q);V.append(p+o*r);Q.append(o)
    F=[[s*k+i,s*k+(i+1)%k,(s+1)*k+(i+1)%k,(s+1)*k+i] for s in range(seg) for i in range(k)];V=np.array(V);obj(V,np.array(F),np.clip(np.array(c)[None]*(1+R.normal(0,.2,(len(V),1))),0,1),np.array(Q),m)
def crown(blobs,cnt,L,c,m,snow=0,var=.18,asp=.55):
    allc=np.array([b[0] for b in blobs]);w=np.array([b[1]**2 for b in blobs]);w/=w.sum();mid=allc.mean(0)
    for (p,r,sq),q in zip(blobs,w):
        n=int(cnt*q);d=R.normal(0,1,(n,3));d/=np.linalg.norm(d,axis=1)[:,None];d[:,2]=np.where(d[:,2]<-.35,-d[:,2],d[:,2]);bump=1+.16*np.sin(d[:,0]*7+p[0]*9)*np.sin(d[:,1]*8+p[1]*5)+.1*np.sin(d[:,2]*13);P=np.array(p)+d*np.array([1,1,sq])*(r*bump*np.cbrt(R.uniform(.45,1.06,n)))[:,None]
        o=P-(mid-[0,0,.25*r]);o/=np.linalg.norm(o,axis=1)[:,None];nn=d*.62+o*.5;nn/=np.linalg.norm(nn,axis=1)[:,None];col=np.array(c)[None]*(1+R.normal(0,var,(n,1)))*(1+R.normal(0,.07,(n,3)))*(1+R.normal(0,.10))
        if snow:
            s=(d[:,2]+R.normal(0,.25,n))>(1-snow);col[s]=np.array([.80,.84,.90])*(1+R.normal(0,.03,(s.sum(),1)))
        leaf(P,nn,L,np.clip(col,.005,.95),m,asp)
def oak(m,c,snow=0,h=4.2,wide=1.,cnt=52000):
    k=R.integers(12,17);B=[]
    for i in range(k):
        a=i*2.4+R.uniform(-.3,.3);q=np.sqrt((i+.5)/k);r=q*1.75*wide;B.append(((np.cos(a)*r,np.sin(a)*r,h*.72+(1-q*q)*1.3+R.normal(0,.22)),R.uniform(.72,1.12)*(1.12-.3*q),.80))
    limb((0,0,0),(R.normal(0,.1),R.normal(0,.1),h*.5),.24,.16,m)
    for b in B[:9]:limb((0,0,h*R.uniform(.35,.5)),np.array(b[0])*[.8,.8,.95],.10,.03,m)
    crown(B,cnt,.17,c,m,snow)
def pine(m,c,snow=0,h=6.6,w=1.35,cnt=46000):
    limb((0,0,0),(0,0,h*.97),.16,.02,m);t=np.sort(R.uniform(.08,1,900));P=[];Q=[];C=[]
    for z in t:
        a=R.uniform(0,6.283);r=w*(1-z)**.85*R.uniform(.75,1.12)+.06;n=int(8+46*r/w);u=np.sqrt(R.uniform(.02,1,n));x=np.cos(a)*r*u+R.normal(0,.05+.05*r,n);y=np.sin(a)*r*u+R.normal(0,.05+.05*r,n);zz=z*h-(u**1.5)*r*.34+R.normal(0,.04,n)+.12;P.append(np.c_[x,y,zz]);k=np.c_[np.cos(a)*np.ones(n)*.75+R.normal(0,.1,n),np.sin(a)*np.ones(n)*.75,.62+.25*u];Q.append(k/np.linalg.norm(k,axis=1)[:,None]);b=np.array(c)*(1+R.normal(0,.13))*(.65+.6*u[:,None])*(1+R.normal(0,.12,(n,1)));s=((u+R.normal(0,.22,n))<snow*1.15*R.uniform(.4,1.5))&(snow>0);b[s]=[.80,.84,.90];C.append(b)
    leaf(np.concatenate(P),np.concatenate(Q),.17,np.clip(np.concatenate(C),.003,.95),m,.32)
def bare(m,snow=0):
    def grow(p,d,L,r,g):
        q=p+d*L;limb(p,q,r,r*.68,m,(.095,.078,.066),5,3,.10)
        if g==0:return
        for i in range(3 if g>2 else 2+int(R.random()<.6)):
            e=d+R.normal(0,.55,3)+[0,0,.12];e/=np.linalg.norm(e);grow(p+d*L*R.uniform(.7,1),e,L*R.uniform(.62,.8),r*.62,g-1)
    grow(np.zeros(3),np.array([.05,0,1.]),1.5,.20,5)
    if snow:crown([((0,0,.0),.9,.12)],2500,.12,(.8,.84,.9),m)
def poplar(m,c,snow=0):
    limb((0,0,0),(0,0,5.5),.14,.03,m);B=[((R.normal(0,.12),R.normal(0,.12),z),.62*np.sin(np.clip((z-.3)/6.6,.08,1)*2.85+.12)+.16,1.25) for z in np.linspace(1.1,6.2,11)];crown(B,42000,.14,c,m,snow)
def bush(m,c,snow=0,k=7):
    B=[((R.normal(0,.75),R.normal(0,.55),R.uniform(.25,.75)),R.uniform(.45,.75),.8) for _ in range(k)];crown(B,24000,.13,c,m,snow)
def rowan(m,c):  # low hedge piece, 3.4 m long
    B=[((x,R.normal(0,.10),R.uniform(.45,.75)),R.uniform(.42,.62),.95) for x in np.linspace(-1.55,1.55,9)];crown(B,30000,.12,c,m)
def hedgesnow(m,c):
    B=[((x,R.normal(0,.10),R.uniform(.45,.75)),R.uniform(.42,.62),.95) for x in np.linspace(-1.55,1.55,9)];crown(B,30000,.12,c,m,.55)
G=(.060,.105,.026);D=(.050,.088,.030);O=(.105,.110,.028);A=(.21,.125,.035);PN=(.024,.052,.026)
L=[('oak1',lambda m:oak(m,G),2.7),('oak2',lambda m:oak(m,O,wide=1.12),2.85),('oak3',lambda m:oak(m,A,wide=.95),2.7),('pop',lambda m:poplar(m,D),2.9),('pine1',lambda m:pine(m,PN),2.75),('pine2',lambda m:pine(m,PN,h=5.6,w=1.55),2.6),('spine1',lambda m:pine(m,PN,.62),2.75),('spine2',lambda m:pine(m,PN,.45,h=5.6,w=1.5),2.6),('bare1',lambda m:bare(m),2.5),('bare2',lambda m:bare(m,1),2.5),('bush1',lambda m:bush(m,G),2.25),('bush2',lambda m:bush(m,O,k=9),2.25),('sbush',lambda m:bush(m,(.05,.06,.035),.6),2.25),('hedge',lambda m:rowan(m,D),2.2),('hedge2',lambda m:rowan(m,G),2.2),('shedge',lambda m:hedgesnow(m,(.055,.065,.04)),2.2)]
out=np.zeros((4*N,4*N,4),'f');nrm=np.zeros((4*N,4*N,3),'f')
for i,(n,f,half) in enumerate(L):
    R=np.random.default_rng(100+i);S=fresh();m=mat();f(m);c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.type='ORTHO';c.data.ortho_scale=2*half;up=half*.93  # the foot of the trunk sits 7% above the bottom edge
    d=Vector((0,-np.cos(EL),np.sin(EL)));c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();u=c.rotation_euler.to_matrix()@Vector((0,1,0));base=.45*half if n[-4:] in('ush1','ush2','bush','edge','dge2') else (.74 if 'pine' in n else .86)*half;c.location=d*30+u*base
    def rd():
        S.render.filepath='/tmp/t.exr';bpy.ops.render.render(write_still=True);im=bpy.data.images.load('/tmp/t.exr',check_existing=False);a=np.empty(N*N*4,'f');im.pixels.foreach_get(a);return a.reshape(N,N,4)[::-1]
    a=rd();bpy.context.view_layer.material_override=None
    Mx=np.array(c.rotation_euler.to_matrix().transposed());e=mat(True)
    for o in S.objects:
        if o.type=='MESH':
            k=o.data.color_attributes['N'];v=np.empty(len(o.data.vertices)*4,'f');k.data.foreach_get('color',v);v=v.reshape(-1,4);v[:,:3]=(v[:,:3]@Mx.T)*.5+.5;k.data.foreach_set('color',v.ravel());o.data.materials[0]=e
    b=rd();r,q=divmod(i,4);out[r*N:r*N+N,q*N:q*N+N]=a;al=np.maximum(b[...,3:],1e-4);nrm[r*N:r*N+N,q*N:q*N+N]=np.where(b[...,3:]>.01,b[...,:3]/al,[.5,.5,1]);print(n,round(float(a[...,3].mean()),2),flush=True)
np.savez_compressed('out/trees.npz',c=out,n=nrm,half=np.array([l[2] for l in L]))
def s(c):c=np.clip(c,0,1);return np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
al=out[...,3:];rgb=out[...,:3]/np.maximum(al,1e-3);Image.fromarray((s(rgb*al+(1-al)*np.array([.12,.12,.06]))*255).astype('u1')).save('/tmp/a.png')
