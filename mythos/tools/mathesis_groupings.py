#!/usr/bin/env python3
"""MATHESIS MAGNA: exact counts behind SAPIENTIA_NOTES.md (non-unique groupings; cost of short foresight)."""
from itertools import product, combinations
def parts(n):
    def go(i,a,m):
        if i==n: yield tuple(a); return
        for b in range(m+1): yield from go(i+1,a+[b],max(m,b+1))
    yield from go(0,[],0)
for n,k in ((2,2),(3,2),(3,3),(4,2),(4,3),(5,3)):
    P=list(parts(n)); subs=range(1,2**k); tot=non=maxm=0; ex=None
    for best in product(subs,repeat=n):
        mn=None;c=0
        for p in P:
            ok=True
            for b in range(max(p)+1):
                x=2**k-1
                for i in range(n):
                    if p[i]==b:x&=best[i]
                if not x: ok=False;break
            if ok:
                z=max(p)+1
                if mn is None or z<mn: mn,c=z,1
                elif z==mn: c+=1
        tot+=1; non+=c>1
        if c>maxm:maxm,ex=c,(best,mn)
    print(f"situations={n} actions={k} problems={tot} non-unique={non} ({non/tot:.1%}) max ties={maxm} example={ex}")
# short foresight: loss of m-step planner vs best as cost falls, q=.7
r=.7/.3
def L(k,c):
    if k==0:return .5
    e=1/(1+r**k); return e+c*k*(1-2*e)/.4
for c in (1e-2,1e-3,1e-4,1e-5): 
    b=min(range(60),key=lambda k:L(k,c)); print("cost",c,"best k",b,"loss",round(L(b,c),6),"one-step planner",round(L(1,c),4),"ratio",round(L(1,c)/L(b,c),1))
