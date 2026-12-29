from units6 import *
import fast_simplification as fs, struct, gzip, base64
from skimage.measure import marching_cubes
lib.verts.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int];lib.grid.argtypes=[C.c_void_p]+[C.c_float]*4+[C.c_int]*3
head=[];blob=b''
for n,f,T,h,b in UN6:
    s=f();s.pack();nx,ny,nz=[int((b[i+3]-b[i])/h)+1 for i in range(3)];g=np.zeros((nx,ny,nz),np.float32);lib.grid(g.ctypes.data,b[0],b[1],b[2],h,nx,ny,nz)
    v,fa,_,_=marching_cubes(g,0);v=v*h+np.array(b[:3]);v,fa=fs.simplify(v.astype(np.float32),fa.astype(np.int32),target_count=T,agg=5);v=np.ascontiguousarray(v,np.float32);k=len(v)
    no=np.zeros((k,3),np.float32);co=np.zeros((k,8),np.float32);bw=np.zeros((k,len(BN)),np.float32);lib.verts(v.ctypes.data,k,s.MA.ctypes.data,no.ctypes.data,co.ctypes.data,len(BN),bw.ctypes.data,2)
    a,bb,c=v[fa[:,0]],v[fa[:,1]],v[fa[:,2]];fn=np.cross(bb-a,c-a)
    if ((fn*(no[fa[:,0]]+no[fa[:,1]]+no[fa[:,2]])).sum(1)<0).mean()>.5:fa=fa[:,::-1].copy()
    lo,hi=v.min(0),v.max(0);q=((v-lo)/(hi-lo)*65535).round().astype('<u2')
    p=q.tobytes()+(no*127).round().clip(-127,127).astype('i1').tobytes()+(co[:,:3]*255).clip(0,255).astype('u1').tobytes()+(np.stack([co[:,7]*255,co[:,3]*255,co[:,4]*255,co[:,5]*255,co[:,6]],1)).clip(0,255).round().astype('u1').tobytes()
    p+=b'\0'*(len(p)%2);head.append(dict(name=n,n=k,t=len(fa),lo=lo.tolist(),hi=hi.tolist(),off=len(blob),io=len(blob)+len(p)));blob+=p+fa.astype('<u2').tobytes();blob+=b'\0'*(-len(blob)%4);print(n,k,len(fa),flush=True)
hj=json.dumps(head,separators=(',',':')).encode();hj+=b' '*(-len(hj)%4);z=gzip.compress(struct.pack('<I',len(hj))+hj+blob,9);json.dump({'gzip':base64.b64encode(z).decode()},open('../war/units.json','w'));print(len(z))
