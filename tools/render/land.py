# Path-traced ground tiles, seen from straight above. 18 m x 18 m, seamless. Each writes colour (lit by an even sky) and height.
import bpy,sys,numpy as np,time
from PIL import Image
W=18.0;N=int(sys.argv[2]) if len(sys.argv)>2 else 1024;SP=int(sys.argv[3]) if len(sys.argv)>3 else 48
R=np.random.default_rng(7)
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.location=(0,0,10);c.data.type='ORTHO';c.data.ortho_scale=W;c.data.clip_end=20
    S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=3;S.render.resolution_x=S.render.resolution_y=N;S.view_settings.view_transform='Raw';S.render.image_settings.file_format='OPEN_EXR_MULTILAYER' if 0 else 'OPEN_EXR';S.render.image_settings.color_depth='32';return S
def mat(rough=.9):
    m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;B=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='C';t.links.new(a.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=rough;B.inputs['Specular IOR Level'].default_value=.15;return m
def obj(V,F,C,m):
    """V (n,3) F (k,3|4) C per vertex rgb"""
    me=bpy.data.meshes.new('o');me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,'f').ravel());k=F.shape[1];me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype='i'));me.update();a=me.color_attributes.new('C','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f').ravel());me.materials.append(m);o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o);return o
def noise(n,beta,seed,lo=0,hi=1e9):
    r=np.random.default_rng(seed);f=np.fft.fftfreq(n)*n;k=np.hypot(*np.meshgrid(f,f));k[0,0]=1;a=k**(-beta);a[(k<lo)|(k>hi)]=0;a[0,0]=0;x=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*a).real;x=(x-x.mean())/x.std();return x
def samp(g,x,y):
    n=len(g);i=np.floor((x/W+.5)*n).astype(int)%n;j=np.floor((y/W+.5)*n).astype(int)%n;return g[j,i]
def wrap(x,y,m=1.0):
    """copies near the border so the tile repeats"""
    ox,oy,ix=[],[],[];idx=np.arange(len(x))
    for a in(-W,0,W):
        for b in(-W,0,W):
            q=(np.abs(x+a)<W/2+m)&(np.abs(y+b)<W/2+m);ox.append(x[q]+a);oy.append(y[q]+b);ix.append(idx[q])
    return np.concatenate(ox),np.concatenate(oy),np.concatenate(ix)
def ground(h,col,m,n=None):
    n=len(h);e=n//8;I=np.arange(-e,n+e+1);x=(I/n-.5)*W;X,Y=np.meshgrid(x,x);H=h[np.ix_(I%n,I%n)];C=col[np.ix_(I%n,I%n)];k=len(I);q=np.arange((k-1)*k).reshape(k-1,k)[:,:-1].ravel();F=np.c_[q,q+1,q+k+1,q+k];o=obj(np.c_[X.ravel(),Y.ravel(),H.ravel()],F,C.reshape(-1,3),m);o.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool));return o
def blades(x,y,z,L,w,lean,az,c0,c1,m,bend=.5,seg=2):
    """tapered bent strips; lean = horizontal reach / length"""
    n=len(x);V=[];C=[];sx,sy=-np.sin(az),np.cos(az)
    for s in range(seg+1):
        t=s/seg;r=L*lean*(t*(1-bend)+t*t*bend);h=L*np.sqrt(np.maximum(.05,1-lean**2*.8))*(t-.25*bend*t*t*lean*2);ww=w*(1-.85*t*t)
        for q in(-1,1):V.append(np.c_[x+np.cos(az)*r+sx*ww*q,y+np.sin(az)*r+sy*ww*q,z+h]);C.append(c0*(1-t)+c1*t)
    V=np.stack(V,1).reshape(-1,3);C=np.stack(C,1).reshape(-1,3);b=np.arange(n)[:,None]*(2*(seg+1));F=np.concatenate([np.c_[b+2*s,b+2*s+1,b+2*s+3,b+2*s+2] for s in range(seg)]);return obj(V,F,C,m)
def leaves(x,y,z,L,w,lean,az,c0,c1,m):
    """broad arched leaves with a folded midrib"""
    n=len(x);T=[0,.3,.65,1.];Wd=[.25,1,.85,.05];V=[];C=[];sx,sy=-np.sin(az),np.cos(az)
    for t,k in zip(T,Wd):
        r=L*lean*t;h=L*(1-lean)*1.6*(t-.72*t*t)
        for q,dz in((-1,.12),(0,0),(1,.12)):V.append(np.c_[x+np.cos(az)*r+sx*w*k*q,y+np.sin(az)*r+sy*w*k*q,z+h+dz*w*k*2]);C.append((c0*(1-t)+c1*t)*(1.18 if q==0 else 1))
    V=np.stack(V,1).reshape(-1,3);C=np.clip(np.stack(C,1).reshape(-1,3),0,1);b=np.arange(n)[:,None]*12;F=np.concatenate([np.c_[b+3*s+a,b+3*s+a+1,b+3*s+a+4,b+3*s+a+3] for s in range(3) for a in(0,1)]);return obj(V,F,C,m)
def stones(x,y,z,s,c,m):
    a=(1+5**.5)/2;P=np.array([(-1,a,0),(1,a,0),(-1,-a,0),(1,-a,0),(0,-1,a),(0,1,a),(0,-1,-a),(0,1,-a),(a,0,-1),(a,0,1),(-a,0,-1),(-a,0,1)])/1.9;Fc=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    n=len(x);J=P[None]*(1+R.normal(0,.22,(n,12,1)))*np.stack([s*R.uniform(.8,1.4,n),s*R.uniform(.7,1.1,n),s*R.uniform(.45,.8,n)],1)[:,None];t=R.uniform(0,6.28,n);X=J[...,0]*np.cos(t)[:,None]-J[...,1]*np.sin(t)[:,None]+x[:,None];Y=J[...,0]*np.sin(t)[:,None]+J[...,1]*np.cos(t)[:,None]+y[:,None];V=np.stack([X,Y,J[...,2]+z[:,None]],-1).reshape(-1,3);F=(Fc[None]+np.arange(n)[:,None,None]*12).reshape(-1,3);return obj(V,F,np.repeat(c,12,0),m)
rgb=lambda *a:np.array(a,'f')
def tint(c,n,s=.12,hue=.05):return np.clip(np.asarray(c)[None]*(1+R.normal(0,s,(n,1)))*(1+R.normal(0,hue,(n,3))),0,1)
def soil(n,dark=1.,seed=3,rough=.02):
    h=noise(n,1.9,seed,2)*rough*1.4+noise(n,.8,seed+1,40)*rough*.55;v=noise(n,1.6,seed+2,2)*.5+noise(n,.7,seed+3,30)*.5;c=rgb(.155,.105,.066)*dark*(1+.22*v[...,None])+rgb(.03,.028,.022)*np.clip(noise(n,1.2,seed+4,3),0,3)[...,None]*dark;return h,np.clip(c,.01,1)
def render(S,name,hmax,blur=.6):
    from scipy.ndimage import gaussian_filter as G
    S.render.filepath=f'/tmp/{name}.exr';bpy.ops.render.render(write_still=True)
    def rd(p):
        i=bpy.data.images.load(p,check_existing=False);a=np.empty(N*N*4,'f');i.pixels.foreach_get(a);return a.reshape(N,N,4)[::-1,:,:3]
    c=rd(S.render.filepath);np.save(f'out/{name}.npy',c.astype('f2'))
    # height: emission of z, one sample
    m=bpy.data.materials.new('z');m.use_nodes=True;t=m.node_tree;t.nodes.clear();g=t.nodes.new('ShaderNodeNewGeometry');s=t.nodes.new('ShaderNodeSeparateXYZ');k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY_ADD';k.inputs[1].default_value=1/hmax;k.inputs[2].default_value=.15;e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(g.outputs['Position'],s.inputs[0]);t.links.new(s.outputs[2],k.inputs[0]);t.links.new(k.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    bpy.context.view_layer.material_override=m;S.cycles.use_denoising=False;S.cycles.samples=8;S.render.filepath=f'/tmp/{name}_h.exr';bpy.ops.render.render(write_still=True);h=rd(S.render.filepath)[...,0];h=G(h,blur,mode='wrap')
    Image.fromarray((np.clip(h,0,1)*255).astype('u1')).save(f'out/{name}_h.png');s=np.clip(c,0,1);s=np.where(s<.0031308,s*12.92,1.055*np.maximum(s,1e-6)**(1/2.4)-.055);Image.fromarray((s*255+.5).astype('u1')).save(f'out/{name}.png');print(name,'mean',c.mean((0,1)).round(3),'h',np.percentile(h,[2,50,98]).round(2),flush=True)
def wheat(S,M):
    h,c=soil(512,.9);ground(h,c,M);rows=88;d=W/rows;L=noise(256,1.7,11,2);y=np.repeat((np.arange(rows)+.5)*d-W/2,260);x=np.tile((np.arange(260)+.5)*W/260-W/2,rows)+R.normal(0,.03,rows*260);y=y+R.normal(0,.022,len(y));k=5;x=np.repeat(x,k)+R.normal(0,.022,len(x)*k);y=np.repeat(y,k)+R.normal(0,.022,len(y)*k)
    x,y,_=wrap(x,y);n=len(x);v=samp(L,x,y);H=(.86+.05*v+R.normal(0,.05,n));az=R.normal(.6,1.1,n)+.35*samp(noise(256,2,12,1),x,y);le=np.clip(R.normal(.20,.09,n)+.05*v,.02,.6);z=np.zeros(n);g=tint(rgb(.50,.33,.12),n,.13,.04)*(1+.10*v[:,None])
    blades(x,y,z,H,np.full(n,.0045),le,az,g*.55,g*.95,M,.5,2);ex=x+np.cos(az)*H*le;ey=y+np.sin(az)*H*le;ez=H*np.sqrt(1-le**2*.8)*(1-.5*le*.5)-.02;e=tint(rgb(.66,.445,.185),n,.15,.05)*(1+.12*v[:,None])
    eL=R.uniform(.08,.125,n);blades(ex,ey,ez,eL,np.full(n,.013),np.clip(R.normal(.80,.15,n),.3,1),az+R.normal(0,.4,n),e*.9,e*1.12,M,.7,2);blades(ex,ey,ez,eL,np.full(n,.011),np.clip(R.normal(.75,.15,n),.3,1),az+R.normal(0,.4,n)+.25,e*.8,e*1.0,M,.7,2)
    q=R.random(n)<.5;blades(x[q],y[q],H[q]*.35,R.uniform(.2,.34,q.sum()),np.full(q.sum(),.008),np.full(q.sum(),.75),R.uniform(0,6.28,q.sum()),tint(rgb(.36,.25,.09),q.sum()),tint(rgb(.5,.36,.15),q.sum()),M);render(S,'wheat',1.1,.7)
def green(S,M):
    h,c=soil(512,.62);ground(h,c,M);rows=36;d=W/rows;p=62;y=np.repeat((np.arange(rows)+.5)*d-W/2,p);x=np.tile((np.arange(p)+.5)*W/p-W/2,rows)+R.normal(0,.03,rows*p);y=y+R.normal(0,.025,len(y));s=np.clip(R.normal(1,.16,len(x))+.10*samp(noise(256,1.7,21,2),x,y),.45,1.5);x,y,i=wrap(x,y);s=s[i];K=13;n=len(x);tone=1+R.normal(0,.10,n)
    for k in range(K):
        a=k*2.399+R.uniform(0,6.28)*0+R.normal(0,.25,n)+i*1.7;f=k/K;L=s*(.12+.20*f)*R.uniform(.85,1.15,n);g=tint(rgb(.085,.175,.035)*(1.45-.55*f),n,.12,.07)*tone[:,None];leaves(x,y,np.full(n,.03+.05*(1-f)),L,L*.32,np.full(n,.35+.55*f),a,g*.75,g*1.15,M)
    w=6000;u,t=R.uniform(-W/2,W/2,(2,w));u,t,_=wrap(u,t);n=len(u);blades(u,t,np.zeros(n),R.uniform(.04,.10,n),np.full(n,.006),np.full(n,.6),R.uniform(0,6.28,n),tint(rgb(.10,.15,.04),n),tint(rgb(.16,.22,.07),n),M);render(S,'green',.45,.9)
def meadow(S,M):
    h,c=soil(512,.8,31,.03);ground(h,c,M);D=noise(256,1.5,32,2);T=noise(256,1.6,33,2)
    for k,(cnt,Lm,cl) in enumerate([(330000,.13,(.10,.135,.038)),(230000,.09,(.13,.155,.05)),(60000,.17,(.24,.21,.09))]):
        x,y=R.uniform(-W/2,W/2,(2,cnt));q=samp(D,x,y)+R.normal(0,.6,cnt)>-2.1 if k<2 else samp(T,x,y)+R.normal(0,.5,cnt)>.5;x,y=x[q],y[q];x,y,_=wrap(x,y,.5);n=len(x);v=samp(T,x,y);col=tint(rgb(*cl),n,.2,.07)*(1+v[:,None]*rgb(.20,.06,.0));blades(x,y,np.zeros(n),Lm*R.uniform(.5,1.3,n),R.uniform(.004,.009,n),np.clip(R.normal(.55,.2,n),.1,.95),R.uniform(0,6.28,n),col*.7,col*1.25,M)
    n=2600;x,y=R.uniform(-W/2,W/2,(2,n));q=samp(noise(256,1.2,35,4),x,y)>.6;x,y,_=wrap(x[q],y[q]);n=len(x)
    for k in range(5):leaves(x+R.normal(0,.05,n),y+R.normal(0,.05,n),np.full(n,.03),R.uniform(.05,.09,n),R.uniform(.02,.035,n),np.full(n,.8),R.uniform(0,6.28,n),tint(rgb(.07,.15,.04),n),tint(rgb(.12,.22,.07),n),M)
    n=260;x,y=R.uniform(-W/2,W/2,(2,n));x,y,_=wrap(x,y);n=len(x);stones(x,y,np.zeros(n),R.lognormal(-2.9,.45,n),tint(rgb(.33,.30,.26),n,.15,.02),M);render(S,'meadow',.35,.8)
def dirt(S,M):
    h,c=soil(900,1.25,41,.022);
    # many overlapping footprints and ruts
    g=(np.arange(900)+.5)/900*W-W/2;X,Y=np.meshgrid(g,g);F=np.zeros((900,900))
    for i in range(1500):
        a,b=R.uniform(-W/2,W/2,2);t=R.normal(1.57,.7)*(1 if R.random()<.5 else -1);dx=(X-a+W/2)%W-W/2;dy=(Y-b+W/2)%W-W/2;s=(np.abs(dx)<.4)&(np.abs(dy)<.4);u=dx[s]*np.cos(t)+dy[s]*np.sin(t);v=-dx[s]*np.sin(t)+dy[s]*np.cos(t);r=(u/.15)**2+(v/.06)**2;F[s]+=-.022*np.exp(-r**2)+.010*np.exp(-(np.sqrt(r)-1.35)**2*8)
    h=h+np.clip(F,-.045,.03);c=c*(1+np.clip(F*9,-.35,.25)[...,None]);ground(h,np.clip(c,.01,1),M);n=1500;x,y=R.uniform(-W/2,W/2,(2,n));x,y,_=wrap(x,y);n=len(x);stones(x,y,np.full(n,.0),R.lognormal(-3.7,.6,n),tint(rgb(.30,.26,.21),n,.2,.03),M)
    n=16000;x,y=R.uniform(-W/2,W/2,(2,n));q=samp(noise(256,1.5,45,2),x,y)+R.normal(0,.5,n)>.35;x,y,_=wrap(x[q],y[q],.5);n=len(x);s=tint(rgb(.42,.31,.15),n,.2,.05);blades(x,y,np.full(n,.02),R.uniform(.08,.28,n),np.full(n,.0045),np.full(n,.99),R.uniform(0,6.28,n),s,s,M);n=9000;x,y=R.uniform(-W/2,W/2,(2,n));q=samp(noise(256,1.5,46,2),x,y)>.9;x,y,_=wrap(x[q],y[q],.5);n=len(x);blades(x,y,np.zeros(n),R.uniform(.04,.1,n),np.full(n,.006),np.full(n,.6),R.uniform(0,6.28,n),tint(rgb(.09,.11,.035),n),tint(rgb(.14,.17,.06),n),M);render(S,'dirt',.22,.9)
def furrow(S,M,snow=False):
    n=1000;h,c=soil(n,.62,51,.028);g=(np.arange(n)+.5)/n*W;X,Y=np.meshgrid(g,g);wob=.05*noise(n,2.2,52,1);k=44;ph=(Y+wob)/W*k;t=np.abs(ph%1-.5)*2;rid=.17*(1-t**1.6);cl=np.clip(noise(n,.9,53,25,220),-1,3)*.022;h=h+rid+cl*(.5+rid*5);c=c*(.55+4.2*rid[...,None])*rgb(1,.93,.88)
    if snow:
        q=np.clip((.115+.035*noise(n,1.8,54,2)-h)/.035,0,1)*.96;q=np.maximum(q,.34*np.clip(noise(n,.6,55,60)+.3,0,1));h=h*(1-q)+np.maximum(h,.065)*q;c=c*(1-q[...,None])+rgb(.78,.82,.88)*q[...,None]
    ground(h,np.clip(c,.008,1),M);m=5200;x,y=R.uniform(-W/2,W/2,(2,m));x,y,_=wrap(x,y);m=len(x);z=samp(h,x,y);cc=tint(rgb(.095,.062,.040) if not snow else rgb(.12,.09,.07),m,.22,.04);
    if snow:cc=np.where(R.random((m,1))<.35,rgb(.75,.79,.85)[None],cc)
    stones(x,y,z,R.lognormal(-3.15,.45,m),cc,M);m=5000;x,y=R.uniform(-W/2,W/2,(2,m));x,y,_=wrap(x,y);m=len(x);s=tint(rgb(.36,.27,.14),m,.2,.05);blades(x,y,samp(h,x,y)+.012,R.uniform(.06,.2,m),np.full(m,.004),np.full(m,.95),R.uniform(0,6.28,m),s,s,M);render(S,'sfurrow' if snow else 'furrow',.34,.8)
def snowy(n,seed,amp=.03):
    h=noise(n,2.3,seed,1)*amp+noise(n,1.5,seed+1,12)*amp*.12;c=np.ones((n,n,1))*rgb(.80,.835,.88)*(1+.02*noise(n,1,seed+2,20)[...,None]);return h,np.clip(c,0,.93)
def stubble(S,M):
    h,c=snowy(700,61,.02);ground(h,c,M);rows=64;y=np.repeat((np.arange(rows)+.5)*W/rows-W/2,300);x=np.tile((np.arange(300)+.5)*W/300-W/2,rows)+R.normal(0,.03,rows*300);y=y+R.normal(0,.018,len(y));q=samp(noise(256,1.7,62,2),x,y)+R.normal(0,.5,len(x))>-.55;x,y=x[q],y[q];k=3;x=np.repeat(x,k)+R.normal(0,.015,len(x)*k);y=np.repeat(y,k)+R.normal(0,.015,len(y)*k);x,y,_=wrap(x,y,.5);n=len(x);s=tint(rgb(.47,.35,.19),n,.2,.05);blades(x,y,samp(h,x,y)-.02,R.uniform(.07,.19,n),np.full(n,.0055),np.clip(R.normal(.3,.2,n),.02,.8),R.uniform(0,6.28,n),s*.8,s*1.1,M,.3,1);render(S,'stubble',.3,.8)
def snow(S,M):
    h,c=snowy(800,71,.05);g=(np.arange(800)+.5)/800*W-W/2;X,Y=np.meshgrid(g,g)
    for j in range(5):
        a,b=R.uniform(-W/2,W/2,2);t=R.uniform(0,6.28)
        for i in range(26):
            t+=R.normal(0,.12);a+=np.cos(t)*.38;b+=np.sin(t)*.38;s=.10*(1 if i%2 else -1);dx=(X-a+np.sin(t)*s+W/2)%W-W/2;dy=(Y-b-np.cos(t)*s+W/2)%W-W/2;m=(np.abs(dx)<.3)&(np.abs(dy)<.3);r=dx[m]**2/.012+dy[m]**2/.012;h[m]-=.05*np.exp(-r**2)
    ground(h,c,M);n=60000;x,y=R.uniform(-W/2,W/2,(2,n));q=samp(noise(256,1.6,75,2),x,y)+R.normal(0,.25,n)>1.05;x,y,_=wrap(x[q],y[q],.5);n=len(x);s=tint(rgb(.27,.22,.12),n,.25,.06);blades(x,y,samp(h,x,y)-.02,R.uniform(.08,.24,n),np.full(n,.005),np.clip(R.normal(.5,.2,n),.05,.95),R.uniform(0,6.28,n),s*.7,s*1.2,M);n=140;x,y=R.uniform(-W/2,W/2,(2,n));x,y,_=wrap(x,y);n=len(x);stones(x,y,samp(h,x,y)-.03,R.lognormal(-2.6,.4,n),tint(rgb(.16,.16,.17),n,.2,.02),M);render(S,'snow',.4,.9)
for n in sys.argv[1].split(','):
    t=time.time();S=fresh();M=mat();{'wheat':wheat,'green':green,'meadow':meadow,'dirt':dirt,'furrow':furrow,'sfurrow':lambda S,M:furrow(S,M,True),'stubble':stubble,'snow':snow}[n](S,M);print(n,round(time.time()-t),'s',flush=True)
