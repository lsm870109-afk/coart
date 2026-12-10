import numpy as np,sys,glob
def load(f):
    V=[];VT=[];F=[]
    for l in open(f,errors='ignore'):
        t=l.split()
        if not t:continue
        if t[0]=='v':V.append([float(x) for x in t[1:4]])
        elif t[0]=='vt':VT.append([float(x) for x in t[1:3]])
        elif t[0]=='f':F.append([[int(y) if y else 0 for y in (x.split('/')+['',''])[:3]] for x in t[1:]])
    return np.array(V),np.array(VT),F
def corners(V,VT,F):
    P=[];U=[]
    for fc in F:
        for v,vt,vn in fc:P.append(V[v-1]);U.append(VT[vt-1])
    return np.array(P),np.array(U)
def grp(u):
    head=(u[:,0]<0.07)&(u[:,1]<0.655);leg=(u[:,0]/0.25<0.5)&((u[:,1]-0.5)/0.5>=0.31)&~head
    return head,leg,~head&~leg
if __name__=='__main__':
    for nm,f in(('원본(머리2.5)','/home/claude/관중_앉음_머리2.5_팔다리원본.obj'),('rev2',glob.glob('/mnt/user-data/attachments/*/4c42c8c0*.obj')[0]),('rev3',glob.glob('/mnt/user-data/attachments/*/e601ebe4*.obj')[0])):
        V,VT,F=load(f);print(nm,'점',len(V),'uv',len(VT),'면',len(F),'면변',set(len(x) for x in F))
        if len(VT)==0:continue
        P,U=corners(V,VT,F);h,l,o=grp(U)
        for g,m in(('머리',h),('다리',l),('몸/팔',o)):
            q=P[m];print(' ',g,m.sum(),'min',q.min(0).round(2),'max',q.max(0).round(2),'크기',(q.max(0)-q.min(0)).round(2))
