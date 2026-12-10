"""Offline hyperelastic equilibrium, acoustic and zero-mode solver, revision 1."""
import itertools
import math
from fractions import Fraction

class Rejected(ValueError):
    pass

def add(a,b,scale=1):
    c=dict(a)
    for k,v in b.items():c[k]=c.get(k,0)+scale*v
    return {k:v for k,v in c.items() if v}

def deriv(a,i):
    out={}
    for k,v in a.items():
        if k[i]:
            kk=list(k);kk[i]-=1;out[tuple(kk)]=v*k[i]
    return out

def shift(a,i,scale=1):
    return {tuple(x+(j==i) for j,x in enumerate(k)):v*scale for k,v in a.items()}

def collapse(a):
    out={}
    for (i,j,k),v in a.items():out[i,j+k]=out.get((i,j+k),0)+v
    return {k:v for k,v in out.items() if v}

def quotient_uv(a):
    """Exact division by u-v; no cancellation near the isotropic center."""
    a=dict(a);q={}
    while a:
        i,j=max(a)
        if i==0: raise Rejected('energy does not have permutation symmetry')
        c=a.pop((i,j));q[i-1,j]=c
        a[i-1,j+1]=a.get((i-1,j+1),0)+c
        if not a[i-1,j+1]:del a[i-1,j+1]
    return q

ENERGY_ALLOWANCE = Fraction(1, 5_000_000)


class Material:
    def __init__(self,terms):
        full={}
        for powers,c in terms:
            for k in set(itertools.permutations(powers)):full[k]=Fraction(c)
        R=collapse(full)
        f1=deriv(full,0);f2=deriv(full,1)
        f11=deriv(f1,0);f12=deriv(f1,1);f22=deriv(f2,1);f23=deriv(f2,2)
        pr=add(shift(f1,0,2),full,-1)
        pt=add(shift(f2,1,2),full,-1)
        q=add(pt,pr,-1)
        # delta*d_delta = 2*x1*d_x1; eta*d_eta = (-4*x1*d_x1+2*x2*d_x2+2*x3*d_x3)/3.
        def eta(a):return add(add(shift(deriv(a,0),0,Fraction(-4,3)),shift(deriv(a,1),1,Fraction(2,3))),shift(deriv(a,2),2,Fraction(2,3)))
        D=shift(deriv(pr,0),0,2);E=eta(pr)
        qd=shift(deriv(q,0),0,2);qh=eta(q)
        G=quotient_uv(add(collapse(f1),collapse(f2),-1))
        polys=[R,collapse(pr),collapse(pt),collapse(D),collapse(E),collapse(qd),collapse(qh),collapse(f1),collapse(f2),collapse(f11),collapse(f12),collapse(f22),collapse(f23),G]
        rc=sum(R.values())
        if rc<=0:raise Rejected('central energy is not positive')
        if sum(abs(v) for v in full.values())/rc>1000:raise Rejected('excessive constitutive cancellation')
        self.center_energy_margin = (rc - max(sum(pr.values()), sum(pt.values()))) / rc
        keys=sorted(set().union(*(p.keys() for p in polys)))
        self.rows=[(i,j,tuple(float(p.get((i,j),0)/rc) for p in polys)) for i,j in keys]
        self.degree=max(max(i,j) for i,j in keys)
        self.normalization=float(rc)
    def state(self,d,h,acoustic=False):
        if not (d>0 and h>0):raise Rejected('nonpositive material density')
        v=h**(2/3);u=(d/v)**2
        if not (.0025<=u<=16 and .0025<=v<=16):raise Rejected('material stretches outside admitted domain')
        us=[1.];vs=[1.]
        for _ in range(self.degree):us.append(us[-1]*u);vs.append(vs[-1]*v)
        n=14 if acoustic else 7
        out=[0.]*n;absolute=[0.]*n
        for i,j,coeff in self.rows:
            w=us[i]*vs[j]
            for k in range(n):
                term=w*coeff[k];out[k]+=term;absolute[k]+=abs(term)
        if not all(math.isfinite(x) for x in out):raise Rejected('nonfinite constitutive state')
        if any(a>1e5*max(1,abs(x)) for a,x in zip(absolute,out)):raise Rejected('ill-conditioned material-state evaluation')
        for k in ([0,3,7,8] if acoustic else [0,3]):
            if absolute[k]>1e6*abs(out[k]):raise Rejected('ill-conditioned density, modulus or acoustic inertia')
        return out,u,v

def qmin(a,b,c):
    """Minimum of a*t^2+b*t+c on [0,1]."""
    m=min(c,a+b+c)
    if a>0 and 0 < -b < 2*a:m=min(m,c-b*b/(4*a))
    return m

def acoustic_margin(values,u,v):
    R,p,pt,D,E,qd,qh,f1,f2,f11,f12,f22,f23,G=values
    if min(f1,f2)<=1e-10:raise Rejected('nonpositive acoustic inertia')
    # B is the inertia-normalized acoustic tensor. t=cos(theta)^2.
    # Its 2x2 block has affine diagonals and offdiag^2=k*t*(1-t).
    a0=1+v*G/f1;a1=(2*u*f11-v*G)/f1
    b0=1+2*v*f22/f2;b1=(u*G-2*v*f22)/f2
    c0=1+v*(f22-f23)/f2;c1=(u*G-v*(f22-f23))/f2
    k=u*v*(2*f12+G)**2/(f1*f2)
    def psd(x0,x1,y0,y1):
        return min(x0,x0+x1,y0,y0+y1,qmin(x1*y1+k,x0*y1+x1*y0-k,x0*y0))
    tau=1e-7
    return min(psd(a0+tau,a1,b0+tau,b1),psd(1-a0+tau,-a1,1-b0+tau,-b1),c0+tau,c0+c1+tau,1-c0+tau,1-c0-c1+tau)

class Problem:
    def __init__(self,material):
        self.mat=material
        full,u,v=material.state(1,1,True);s=full[:7]
        if acoustic_margin(full,u,v)<-1e-14:raise Rejected('exact-center acoustic violation')
        R,p,pt,D,E,qd,qh=s
        if min(p,D,D+E)<=1e-8:raise Rejected('central pressure or bulk response not positive')
        if material.center_energy_margin < -ENERGY_ALLOWANCE:raise Rejected('central dominant energy condition')
        self.d2=-((R+p)*(R/3+p)+R*E)/(2*D)
        self.h2=(3*self.d2+R)/5
        self.phi2=(R/3+p)/2
        self.chi0=3*(D+E)
        self.center=s
    def initial(self,r):
        return [1+self.d2*r*r,1+self.h2*r*r,r**3/3,self.phi2*r*r,1.,self.chi0]
    def rhs(self,r,y):
        d,h,m,phi,z,x=y
        s,_,_=self.mat.state(d,h)
        R,p,pt,D,E,qd,qh=s
        g=1-2*m/r
        if min(g,D,R+p)<=1e-9 or abs(phi)>40:raise Rejected('horizon, degeneracy or excessive redshift')
        sg=math.sqrt(g);q=pt-p;H=R+p
        dh=-3*(h-d/sg)/r;ph=(m+r**3*p)/(r*r*g)
        dp=2*q/r-H*ph;dd=d/D*(dp-E*dh/h)
        dz=(-(3+3*E/D)*z+sg*math.exp(-3*phi)*x/D)/r
        pot=4*((qd-q)/r)**2+D*((2*q-6*qh)/r**2-4*dp/r+(6*q/r-dp)*ph-2*H*p/g)
        dx=3*E*x/(r*D)-math.exp(3*phi)/sg*r*pot*z/D
        ans=[dd,dh,r*r*R,ph,dz,dx]
        if not all(math.isfinite(x) and abs(x)<1e12 for x in ans):raise Rejected('unresolved derivative')
        return ans

def rk4(problem,r,y,h):
    k1=problem.rhs(r,y)
    k2=problem.rhs(r+h/2,[a+h*b/2 for a,b in zip(y,k1)])
    k3=problem.rhs(r+h/2,[a+h*b/2 for a,b in zip(y,k2)])
    k4=problem.rhs(r+h,[a+h*b for a,b in zip(y,k3)])
    return [a+h*(b+2*c+2*d+e)/6 for a,b,c,d,e in zip(y,k1,k2,k3,k4)]

def integrate(material,n=2048,audit=True):
    prob=Problem(material);h=1/n;r=h/4
    if max(abs(prob.d2),abs(prob.h2),abs(prob.phi2))*r*r>1e-6:raise Rejected('central expansion is underresolved')
    y=prob.initial(r);profile=[(r,tuple(y))]
    margin=1.;energy=1.;minz=1.;maxstep=0.
    # All submitted laws have the same workload cap; no submitted profiles are trusted.
    for step in range(12*n):
        ss,u,v=material.state(y[0],y[1],audit)
        R,p,pt,D,E,qd,qh=ss[:7]
        if audit:
            margin=min(margin,acoustic_margin(ss,u,v))
            energy=min(energy,R-p,R-pt,p,pt)
            if margin < -1e-14:raise Rejected('acausal or imaginary acoustic direction')
            if min(R-p,R-pt,p,pt)<-float(ENERGY_ALLOWANCE):raise Rejected('negative pressure or dominant energy violation')
        minz=min(minz,y[4])
        if minz<=1e-6:raise Rejected('zero-mode node: radial stability fails')
        yn=rk4(prob,r,y,h)
        sn,_,_=material.state(yn[0],yn[1])
        if sn[1]<=0:
            lo=0.;hi=h
            # Locate the first free surface using the same differential equations.
            for _ in range(30):
                mid=(lo+hi)/2;ym=rk4(prob,r,y,mid)
                if material.state(ym[0],ym[1])[0][1]>0:lo=mid
                else:hi=mid
            yn=rk4(prob,r,y,(lo+hi)/2);r+=(lo+hi)/2
            if r>=12:raise Rejected('free surface exceeds radius cap')
            maxstep=max(maxstep,max(abs(a-b)/(1+abs(a)) for a,b in zip(y,yn)))
            if maxstep>(.02 if n>=2048 else .5):raise Rejected('free-surface interval is underresolved')
            ss,u,v=material.state(yn[0],yn[1],True)
            prob.rhs(r,yn)  # Audit the final weighted state, not just RK stages.
            margin=min(margin,acoustic_margin(ss,u,v));energy=min(energy,ss[0]-ss[1],ss[0]-ss[2],ss[2])
            minz=min(minz,yn[4])
            if margin < -1e-14:raise Rejected('free-surface acoustic violation')
            if energy < -float(ENERGY_ALLOWANCE):raise Rejected('free-surface energy violation')
            if minz <= 1e-6:raise Rejected('free-surface mode node')
            surf=yn[5]/(prob.chi0*max(abs(yn[4]),1e-12))
            profile.append((r,tuple(yn)))
            return {'profile':profile,'C':yn[2]/r,'radius':r,'mass':yn[2],'surface_mode':surf,'min_mode':minz,'acoustic_margin':margin,'energy_margin':energy,'steps':step+1,'state':yn,'maxstep':maxstep}
        maxstep=max(maxstep,max(abs(a-b)/(1+abs(a)) for a,b in zip(y,yn)))
        if maxstep>(.02 if n>=2048 else .5):raise Rejected('radial profile is underresolved')
        y=yn;r+=h
        profile.append((r,tuple(y)))
    raise Rejected('no free surface before radius cap')
