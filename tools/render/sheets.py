import numpy as np,sys;from PIL import Image
from scipy.ndimage import gaussian_filter as G
T='/home/claude/anujmistry1985/tabletop-thunder/web/';W='/home/claude/war/'
o=lambda n:np.asarray(Image.open(T+n+'.jpg').convert('RGB'))
A,L,B=o('fx_alpha'),o('fx_lum'),o('fx_blast');n=1344//6;ids=[3,5,7,9,11,13,15,17,19,21,23,25,27,29,31,33];S=np.zeros((1024,1024,3),'u1');Q=S.copy()
for k,i in enumerate(ids):
    y,x=i//6*n,i%6*n;f=lambda a:np.asarray(Image.fromarray(a[y:y+n,x:x+n]).resize((256,256),Image.LANCZOS));Y,X=k//4*256,k%4*256;a,l=f(A),f(L);S[Y:Y+256,X:X+256]=np.dstack([l[...,0],a[...,1],a[...,0]]);Q[Y:Y+256,X:X+256]=f(B)
Image.fromarray(S).save(W+'smoke.jpg',quality=84);Image.fromarray(Q).save(W+'blast.jpg',quality=84);Image.fromarray(np.vstack([S,Q])[::2,::2]).save('/tmp/a.png')
# painted, weathered timber: twelve staves around, seamless
N=1024;r=np.random.default_rng(3)
def an(ax,ay,b,seed):
    q=np.random.default_rng(seed);fx=np.fft.fftfreq(N)*N;X,Y=np.meshgrid(fx,fx);k=np.hypot(X*ax,Y*ay);k[0,0]=1;h=k**-b;h[0,0]=0;x=np.fft.ifft2(np.fft.fft2(q.normal(size=(N,N)))*h).real;return (x-x.mean())/x.std()
u=np.arange(N)/N*12;U,V=np.meshgrid(u,np.arange(N)/N);wob=.03*an(1,3,1.6,5);p=(U+wob)%12;i=np.floor(p).astype(int)%12;f=p-np.floor(p);e=np.minimum(f,1-f);tone=r.normal(0,1,12)[i];shift=r.uniform(0,1,12)[i]
gr=an(.16,2.2,1.0,7);fine=an(.1,3.,.55,8);big=an(1,1.2,1.5,9);joint=np.abs(((V*2+shift)%1)-.5);cut=np.exp(-(joint/.0035)**2)
gap=np.exp(-(e/.032)**2);rnd=np.clip(e/.16,0,1)**.5
h=.55+.22*rnd-.55*gap-.4*cut+.05*gr+.035*fine+.04*tone
chip=big*.75+gr*.35+fine*.3-1.35+.9*np.exp(-(e/.09)**2)+.8*np.exp(-(joint/.03)**2);chip=1/(1+np.exp(-chip*7))
# nails either side of each joint
nl=np.zeros((N,N))
for s in range(12):
    for j in(0,1):
        for d in(-.022,.022):
            for off in(.25,.75):
                x=(s+off)/12*N;y=((.5+j-r.permutation(1)[0]*0-0)/2*N-np.unique(shift[i==s])[0]/2*N+d*N)%N;yy=(np.arange(N)[:,None]-y+N/2)%N-N/2;xx=(np.arange(N)[None]-x+N/2)%N-N/2;nl+=np.exp(-((yy**2+xx**2)/22)**2)
h=h-.06*chip+.16*nl;t=.5+.13*gr+.10*fine+.10*tone-.35*gap-.3*cut-.25*nl
Image.fromarray((np.clip(np.dstack([h,t,np.clip(chip,0,1)]),0,1)*255).astype('u1')).save(W+'wood.jpg',quality=86);Image.fromarray((np.clip(np.dstack([h,t,chip]),0,1)*255).astype('u1')).resize((512,512)).save('/tmp/b.png')
# trees
import os
z=np.load('out/trees.npz')if os.path.exists('out/trees.npz') else None
def srgb(c):c=np.clip(c,0,1);return np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
def dil(c,a,k=5):
    c=c*a;w=a.copy();o=c/np.maximum(w,1e-3)
    for s in(2,4,8,16):
        cc=np.dstack([G(c[...,q],s) for q in range(3)]);ww=G(w[...,0],s)[...,None];o=np.where(w>.05,o,np.where(ww>1e-3,cc/np.maximum(ww,1e-3),o))
    return o
if z is not None:
    nz=-z['n'];nz=nz/np.maximum(np.linalg.norm(nz,axis=2,keepdims=True),1e-3)*.5+.5
    a=np.clip(z['c'][...,3:],0,1);c=z['c'][...,:3]/np.maximum(a,1e-3);m=dil(c,(a>.35)*1.);Image.fromarray((np.dstack([srgb(m),a])*255).astype('u1'),'RGBA').save(W+'trees.webp',quality=84,alpha_quality=85,exact=True,method=6);Image.fromarray((dil(nz,(a>.35)*1.)*255).clip(0,255).astype('u1')).resize((640,640),Image.LANCZOS).save(W+'trees_n.jpg',quality=86);print(z['half'].tolist())
os.makedirs(W+'ground',exist_ok=True)
for g in 'wheat,green,meadow,dirt,furrow,sfurrow,stubble,snow'.split(','):
    i=Image.open(f'out/{g}.png')
    if i.size[0]<1024:print('draft',g);
    i.save(W+f'ground/{g}.jpg',quality=80,optimize=True);Image.open(f'out/{g}_h.png').save(W+f'ground/{g}_h.jpg',quality=74,optimize=True)
os.system(f'du -k {W}ground/* {W}*.webp {W}*.jpg')
