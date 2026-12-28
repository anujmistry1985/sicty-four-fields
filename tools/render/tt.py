# load a skinned mesh of Tabletop Thunder, posed
import json,base64,numpy as np
R='/home/claude/anujmistry1985/tabletop-thunder/web/';D=json.load(open(R+'models.json'))
b=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def mesh(n):
    m=D['mesh'][n];return dict(p=b(m['p'],'<i2').reshape(-1,m.get('ps',4))[:,:3]/32767*m['s'] if len(b(m['p'],'<i2'))//m['v']==4 else b(m['p'],'<i2').reshape(-1,3)/32767*m['s'],n=b(m['n'],'i1').reshape(m['v'],-1)[:,:3]/127.,u=b(m['u'],'<u2').reshape(m['v'],-1)[:,:2]/65535,b=b(m['b'],'u1').reshape(m['v'],-1)[:,:2],w=b(m['w'],'u1').reshape(m['v'],-1)[:,0]/255,i=b(m['i'],'<u2').reshape(-1,3))
def rig(k):
    a=D['anim'][k];return a['ix'],b(a['d'],'<f4').reshape(a['f'],a['b'],3,4)
def pose(m,F):
    P=np.c_[m['p'],np.ones(len(m['p']))];A=np.einsum('nij,nj->ni',F[m['b'][:,0]],P);B=np.einsum('nij,nj->ni',F[m['b'][:,1]],P);return A*m['w'][:,None]+B*(1-m['w'][:,None])
if __name__=='__main__':
    for n in('body0','body1','horse0','horse1','musket1','pack1','sabre1'):
        m=mesh(n);print(n,m['p'].min(0).round(2),m['p'].max(0).round(2),len(m['i']))
