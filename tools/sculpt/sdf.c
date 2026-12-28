#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef struct{int type,op,layer,bone,mat,pn;float k,s;float M[12];float p[8];float poly[64];float bc[3],br;}Prim;
typedef struct{int disp;float amp,freq,k;}Layer;
typedef struct{float x,y,z;}V;
static Prim*P;static int N;static Layer*L;static int NL;
void setup(void*p,int n,void*l,int nl){P=p;N=n;L=l;NL=nl;}
int psize(){return sizeof(Prim);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float mx(float a,float b){return a>b?a:b;}
static inline float mn(float a,float b){return a<b?a:b;}
static inline float len2(float a,float b){return sqrtf(a*a+b*b);}
static inline float len3(float a,float b,float c){return sqrtf(a*a+b*b+c*c);}
static inline float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777215.f;}
static float noise(float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int X=fx,Y=fy,Z=fz;x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define H(a,b,c) hsh(X+a,Y+b,Z+c)
#define LP(a,b,t) ((a)+((b)-(a))*(t))
return LP(LP(LP(H(0,0,0),H(1,0,0),x),LP(H(0,1,0),H(1,1,0),x),y),LP(LP(H(0,0,1),H(1,0,1),x),LP(H(0,1,1),H(1,1,1),x),y),z);}
static float poly2(const float*v,int n,float x,float y){float d=1e9;int s=1;for(int i=0,j=n-1;i<n;j=i++){float ix=v[2*i],iy=v[2*i+1],jx=v[2*j],jy=v[2*j+1];float ex=jx-ix,ey=jy-iy,wx=x-ix,wy=y-iy;float t=cl((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12f),0,1);float bx=wx-ex*t,by=wy-ey*t;d=mn(d,bx*bx+by*by);int c1=y>=iy,c2=y<jy,c3=ex*wy>ey*wx;if((c1&&c2&&c3)||(!c1&&!c2&&!c3))s=-s;}return s*sqrtf(d);}
static float prim(const Prim*q,V w){const float*M=q->M,*p=q->p;float x=M[0]*w.x+M[1]*w.y+M[2]*w.z+M[3],y=M[4]*w.x+M[5]*w.y+M[6]*w.z+M[7],z=M[8]*w.x+M[9]*w.y+M[10]*w.z+M[11];float d=1e9;
switch(q->type){
case 0:{float a=x/p[0],b=y/p[1],c=z/p[2];float k0=len3(a,b,c);float k1=len3(a/p[0],b/p[1],c/p[2]);d=k1<1e-6?-mn(p[0],mn(p[1],p[2])):k0*(k0-1)/k1;}break;
case 1:{/*tube a=0 along to b=(p0,p1,p2) r p3->p4*/float bb=p[0]*p[0]+p[1]*p[1]+p[2]*p[2];float t=cl((x*p[0]+y*p[1]+z*p[2])/bb,0,1);d=len3(x-p[0]*t,y-p[1]*t,z-p[2]*t)-(p[3]+(p[4]-p[3])*t);}break;
case 2:{/*bezier 0,b(p0-2),c(p3-5) r p6->p7*/float best=1e9;float lx=0,ly=0,lz=0;const int S=14;for(int i=1;i<=S;i++){float t=i/(float)S,u=1-t;float cx=2*u*t*p[0]+t*t*p[3],cy=2*u*t*p[1]+t*t*p[4],cz=2*u*t*p[2]+t*t*p[5];float ex=cx-lx,ey=cy-ly,ez=cz-lz,wx=x-lx,wy=y-ly,wz=z-lz;float h=cl((ex*wx+ey*wy+ez*wz)/(ex*ex+ey*ey+ez*ez+1e-12f),0,1);float tt=(i-1+h)/S;float dd=len3(wx-ex*h,wy-ey*h,wz-ez*h)-(p[6]+(p[7]-p[6])*tt);if(dd<best)best=dd;lx=cx;ly=cy;lz=cz;}d=best;}break;
case 3:{float a=fabsf(x)-p[0]+p[3],b=fabsf(y)-p[1]+p[3],c=fabsf(z)-p[2]+p[3];d=len3(mx(a,0),mx(b,0),mx(c,0))+mn(mx(a,mx(b,c)),0)-p[3];}break;
case 4:d=len2(len2(x,z)-p[0],y)-p[1];break;
case 5:d=poly2(q->poly,q->pn,len2(x,z),y)-p[0];break;
case 6:{float e=poly2(q->poly,q->pn,x,y);float hz=p[0];if(p[2]>0){hz=mx(p[0]*cl(-e/p[2],0,1),0.004f);}float a=e+p[1],b=(fabsf(z)-hz)+p[1];d=(p[2]>0?.6f:1)*(mn(mx(a,b),0)+len2(mx(a,0),mx(b,0))-p[1]);}break;
case 7:{/*ruff R0 R1 thick n amp slope*/float r=len2(x,z),a=atan2f(x,z);float t=cl((r-p[0])/(p[1]-p[0]),0,1.1f);float yy=y-p[5]*t-p[4]*t*sinf(a*p[3]);d=mx(fabsf(yy)-p[2],mx(p[0]-r,r-p[1]))*.45f;}break;
case 8:{/*crenel ring: R thick h n gap*/float r=len2(x,z),a=atan2f(x,z);d=mx(fabsf(r-p[0])-p[1],fabsf(y)-p[2]);float sg=6.2831853f/p[3];float aa=a-sg*roundf(a/sg);float c=mx(fabsf(aa)*r-p[4],-(y-p[5]));d=mx(d,-c);}break;
}return d*q->s;}
static float smin(float a,float b,float k){if(k<=1e-5f)return mn(a,b);float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
static float disp(const Layer*l,V p){float f=l->freq;switch(l->disp){
case 1:{float n=noise(p.x*f,p.y*f*.28f+p.z*f*.2f,p.z*f);float m=noise(p.x*f*2.1f+7,p.y*f*.5f,p.z*f*2.1f);return l->amp*((1-fabsf(2*n-1))*.7f+m*.5f-.6f);}
case 2:{/*feather/scale rows*/float a=atan2f(p.x,p.z);float v=p.y*f;float row=floorf(v);float fr=v-row;float u=a*(f*.42f)+(((int)row)&1?.5f:0);float c=fabsf(u-floorf(u)-.5f)*2;float e=fr-c*c*.55f;return -l->amp*(e<0?e+1:e)*1.0f+l->amp*.4f;}
case 3:{/*folds*/float a=atan2f(p.x,p.z);float t=cl((1.15f-p.y)/.9f,0,1);float n=noise(p.x*2.f,p.y*1.2f,p.z*2.f);return l->amp*t*(sinf(a*f+n*5)+.45f*sinf(a*f*2.3f+n*9+1.7f));}
case 4:return l->amp*(noise(p.x*f,p.y*f,p.z*f)-.5f);
case 5:{/*vertical slashes on puffs*/float a=atan2f(p.z,fabsf(p.x)-.44f);return l->amp*fabsf(sinf(a*f));}
}return 0;}
static float ev(V p,float*pd,int bl,float mg){float ld[80];for(int i=0;i<NL;i++)ld[i]=1e9;
for(int i=0;i<N;i++){const Prim*q=P+i;if(!pd){float cd=len3(p.x-q->bc[0],p.y-q->bc[1],p.z-q->bc[2])-q->br;if(q->op==2)continue;if(cd>mg){if(q->op==0&&cd<ld[q->layer])ld[q->layer]=smin(ld[q->layer],cd,0);continue;}}
float d=prim(q,p);if(pd)pd[i]=d;if(q->op==0)ld[q->layer]=ld[q->layer]>1e8?d:smin(ld[q->layer],d,q->k);else if(q->op==1)ld[q->layer]=-smin(-ld[q->layer],d,q->k);}
float d=1e9;for(int i=0;i<NL;i++){if(ld[i]<.08f&&L[i].disp)ld[i]+=disp(L+i,p);d=d>1e8?ld[i]:smin(d,ld[i],L[i].k);}
return d;}
void grid(float*o,float x0,float y0,float z0,float h,int nx,int ny,int nz){int B=8;
#pragma omp parallel for schedule(dynamic) collapse(2)
for(int bx=0;bx<nx;bx+=B)for(int by=0;by<ny;by+=B)for(int bz=0;bz<nz;bz+=B){V c={x0+(bx+4)*h,y0+(by+4)*h,z0+(bz+4)*h};float d=ev(c,0,0,.25f);int skip=fabsf(d)>B*h*1.9f;for(int i=bx;i<bx+B&&i<nx;i++)for(int j=by;j<by+B&&j<ny;j++)for(int k=bz;k<bz+B&&k<nz;k++){V p={x0+i*h,y0+j*h,z0+k*h};o[((size_t)i*ny+j)*nz+k]=skip?d:ev(p,0,0,.12f);}}}
static V grad(V p,float e){float a=ev((V){p.x+e,p.y-e,p.z-e},0,0,.12f),b=ev((V){p.x-e,p.y-e,p.z+e},0,0,.12f),c=ev((V){p.x-e,p.y+e,p.z-e},0,0,.12f),d=ev((V){p.x+e,p.y+e,p.z+e},0,0,.12f);V n={a-b-c+d,-a-b+c+d,-a+b-c+d};float l=len3(n.x,n.y,n.z)+1e-9f;n.x/=l;n.y/=l;n.z/=l;return n;}
static float ao(V p,V n){float o=0,w=0;for(int i=0;i<18;i++){float u=(i+.5f)/18,ph=i*2.399963f;float z=1-2*u,r=sqrtf(1-z*z);V d={r*cosf(ph)+n.x*1.05f,z+n.y*1.05f,r*sinf(ph)+n.z*1.05f};float l=len3(d.x,d.y,d.z);d.x/=l;d.y/=l;d.z/=l;float t=.02f,oc=1;for(int k=0;k<9;k++){V q={p.x+n.x*.012f+d.x*t,p.y+n.y*.012f+d.y*t,p.z+n.z*.012f+d.z*t};float h=ev(q,0,0,.3f);oc=mn(oc,h*3.2f/t);if(oc<0.02f){oc=0;break;}t+=mx(h,.035f);if(t>.65f)break;}o+=cl(oc,0,1);w+=1;}return o/w;}
/* mats: r g b metal rough emis kind _ */
static void shade(V p,const float*mats,float*col,int nb,float*bw){float*pd=alloca(sizeof(float)*N);ev(p,pd,0,0);float dm=1e9;int lay=0;float ld[80];for(int i=0;i<NL;i++)ld[i]=1e9;for(int i=0;i<N;i++)if(P[i].op==0){float d=pd[i];ld[P[i].layer]=ld[P[i].layer]>1e8?d:smin(ld[P[i].layer],d,P[i].k);}else if(P[i].op==1)ld[P[i].layer]=-smin(-ld[P[i].layer],pd[i],P[i].k);
for(int i=0;i<NL;i++){float v=ld[i]+(L[i].disp?disp(L+i,p):0);if(v<dm){dm=v;lay=i;}}
float m0=1e9;for(int i=0;i<N;i++)if(P[i].op==0&&P[i].layer==lay)m0=mn(m0,pd[i]);float W=0;float c[7]={0};for(int b=0;b<nb;b++)bw[b]=0;
float bestk=-1;for(int i=0;i<N;i++)if(P[i].op==0&&P[i].layer==lay){float w=expf(-(pd[i]-m0)/.009f);const float*m=mats+8*P[i].mat;for(int j=0;j<6;j++)c[j]+=w*m[j];W+=w;if(w>bestk){bestk=w;c[6]=m[6];}float w2=expf(-(pd[i]-m0)/.035f);bw[P[i].bone]+=w2;}
for(int j=0;j<6;j++)c[j]/=W;
for(int i=0;i<N;i++)if(P[i].op==2&&P[i].layer==lay){float t=cl(.5f-pd[i]/mx(P[i].k,.004f),0,1);const float*m=mats+8*P[i].mat;for(int j=0;j<6;j++)c[j]+=(m[j]-c[j])*t;if(t>.5f)c[6]=m[6];}
for(int j=0;j<7;j++)col[j]=c[j];}
void verts(float*v,int n,const float*mats,float*nor,float*col,int nb,float*bw,int proj){
#pragma omp parallel for schedule(dynamic,64)
for(int i=0;i<n;i++){V p={v[3*i],v[3*i+1],v[3*i+2]};for(int k=0;k<proj;k++){V g=grad(p,.004f);float d=cl(ev(p,0,0,.12f),-.02f,.02f);p.x-=g.x*d*.8f;p.y-=g.y*d*.8f;p.z-=g.z*d*.8f;}v[3*i]=p.x;v[3*i+1]=p.y;v[3*i+2]=p.z;V g=grad(p,.006f);nor[3*i]=g.x;nor[3*i+1]=g.y;nor[3*i+2]=g.z;shade(p,mats,col+8*i,nb,bw+nb*i);col[8*i+7]=ao(p,g);}}
void render(unsigned char*o,int W,int Hh,const float*cam,const float*mats,int nb){/*cam: yaw, cy, dist, halfheight*/float ya=cam[0],cy=cam[1],hh=cam[3];V f={-sinf(ya),-.12f,-cosf(ya)};float l=len3(f.x,f.y,f.z);f.x/=l;f.y/=l;f.z/=l;V r={cosf(ya),0,-sinf(ya)};V u={r.y*f.z-r.z*f.y,r.z*f.x-r.x*f.z,r.x*f.y-r.y*f.x};
#pragma omp parallel for schedule(dynamic,4)
for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){float a=(x+.5f-W/2.f)/(Hh/2.f)*hh,b=-(y+.5f-Hh/2.f)/(Hh/2.f)*hh;V p={r.x*a+u.x*b-f.x*3,cy+r.y*a+u.y*b-f.y*3,r.z*a+u.z*b-f.z*3};float t=0,d=1;int k;for(k=0;k<140;k++){d=ev(p,0,0,.4f);if(d<.0015f)break;d*=.75f;t+=d;if(t>6)break;p.x+=f.x*d;p.y+=f.y*d;p.z+=f.z*d;}unsigned char*q=o+3*(y*W+x);if(t>6||k==140&&d>.02f){q[0]=30;q[1]=34;q[2]=44;continue;}V n=grad(p,.004f);float c[8];float bw[32];shade(p,mats,c,nb,bw);float A=ao(p,n);
V L1={r.x*-.5f-f.x*.5f,.75f,r.z*-.5f-f.z*.5f};float l1=len3(L1.x,L1.y,L1.z);float df=mx((n.x*L1.x+n.y*L1.y+n.z*L1.z)/l1,0);V hv={L1.x/l1-f.x,L1.y/l1-f.y,L1.z/l1-f.z};float hl=len3(hv.x,hv.y,hv.z);float ro=c[4];float nh=mx((n.x*hv.x+n.y*hv.y+n.z*hv.z)/hl,0);float sp=powf(nh,2/(ro*ro*ro+.01f))*(1.2f-ro);float fr=powf(1-mx(-(n.x*f.x+n.y*f.y+n.z*f.z),0),3);for(int j=0;j<3;j++){float al=c[j]*c[j];float v=al*(df*1.3f*(1-c[3]*.5f)+.35f*A)*A+sp*(c[3]>0.5?al*3:.25f)*A+fr*.25f*A+al*c[5]*1.5f;v=v/(1+v*.35f);q[j]=cl(sqrtf(mx(v,0))*255,0,255);}}}
