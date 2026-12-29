# the real outline of every miniature, for its shadow
exec(open('/home/claude/lib/w9.py').read().split("with sync_playwright")[0].replace("sys.argv","['x','0']"))
import base64,numpy as np
from scipy.ndimage import gaussian_filter as Gf
with sync_playwright() as p:
    b,pg,logs=open_page(p,512,768,1);pg.evaluate("__w.begin(0,1)");stp(pg,80);o=np.zeros((192,768));sh=Image.new('L',(768,192))
    for t in range(1,7):
        u=pg.evaluate("""t=>{const w=__w,T=w.THREE,S=w.pic.scene,any=[...w.hosts.values()][0],A=any.constructor;for(const q of w.hosts.values())q.show(false);w.land.men.lod(999);w.land.world.visible=false;const h=new A(any.kit,t,-9,true),m=h.M[0];h.dir=h.home=0;m.ox=m.oz=m.x=m.z=0;m.d=m.fc={1:-.9,2:1.5708,3:-1.1,4:0,5:0,6:0}[t];m.k={1:.62,2:.50,3:.62,4:1.0,5:.62,6:1.0}[t];h.alt=t===5?-.4:0;for(let i=0;i<3;i++)h.write(0,1);
          const vis=S.children.map(o=>[o,o.visible]);for(const o of S.children)if(!(o.isInstancedMesh&&(o.aC||Object.values(h.B||{}).includes(o)))&&!o.isLight)o.visible=false;for(const q of any.kit.men.pools)if(q===any.kit.men.P.low[0])q.visible=false;const bg=S.background;S.background=new T.Color(0,1,0);
          const top=t===5,c=new T.OrthographicCamera(-.80,.80,1.20,-1.20,.01,50);if(top){c.position.set(0,9,0);c.up.set(0,0,1);c.lookAt(0,0,0);}else{c.position.set(0,1.0,9);c.lookAt(0,1.0,0);}const r=w.pic.r;r.setRenderTarget(null);r.autoClear=true;r.render(S,c);const u=document.querySelector('#gl').toDataURL('image/png');for(const[o,v]of vis)o.visible=v;S.background=bg;h.free_();return u}""",t)
        im=np.asarray(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').resize((512,768))).astype(float);m=~((im[...,1]>150)&(im[...,0]<90)&(im[...,2]<90));ys,xs=np.nonzero(m);print(t,xs.min(),xs.max(),ys.min(),ys.max())
        m=m[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(float);h,w=m.shape;H=160;W=min(112,int(w*H/h));
        if w*H/h>112:H=int(h*112/w)
        q=np.asarray(Image.fromarray((m*255).astype('u1')).resize((W,H),Image.LANCZOS))/255.;c=np.zeros((192,128));c[192-8-H:192-8,64-W//2:64-W//2+W]=q;c=np.clip(Gf(c,1.6)*.75+Gf(c,4.)*.25,0,1);o[:,(t-1)*128:t*128]=c
    Image.fromarray((o*255).astype('u1')).save('/home/claude/war/shade.png');Image.fromarray((o*255).astype('u1')).resize((1536,384)).save('/tmp/b.png');b.close()
