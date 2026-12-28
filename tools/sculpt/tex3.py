import numpy as np
from PIL import Image
N=512
def fr(seed,a,lo=1,hi=256):
    r=np.random.default_rng(seed);f=np.fft.fft2(r.normal(size=(N,N)));k=np.fft.fftfreq(N)*N;K=np.hypot(*np.meshgrid(k,k));w=np.where((K>=lo)&(K<=hi),1/np.maximum(K,1)**a,0);x=np.real(np.fft.ifft2(f*w));x=(x-x.mean())/x.std();return x
def n01(x,s=2.4):return np.clip(x/(2*s)+.5,0,1)
R=n01(fr(1,1.45,2)*.8+fr(2,.7,24,200)*.45)
# strands, for grain and cloth
r=np.random.default_rng(5);f=np.fft.fft2(r.normal(size=(N,N)));kx=np.fft.fftfreq(N)*N;X,Y=np.meshgrid(kx,kx);w=np.exp(-(Y/5.)**2)*np.where(np.abs(X)>5,1/np.maximum(np.abs(X),1)**.55,0);g=np.real(np.fft.ifft2(f*w));G=n01((g-g.mean())/g.std(),2.2)
b=np.abs(fr(9,1.5,3,120));B=np.clip(1-b/1.1,0,1)**1.6*.8+.2*n01(fr(12,.8,10,200))
Image.fromarray((np.stack([R,G,B],-1)*255).astype(np.uint8)).save('../war/earth.png')
