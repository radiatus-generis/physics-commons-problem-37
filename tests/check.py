#!/usr/bin/env python3
"""Trusted offline checker. The local solver uses only the Python standard library."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import stat
import sys
import time

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'files'))
from solver import Material, Rejected, integrate

BUILTIN_RECORDS = '{\n  "schema_version": 1,\n  "published_record": {\n    "value": 0.389,\n    "match_tol": 0.0005,\n    "source": "https://doi.org/10.1103/PhysRevD.106.L041502",\n    "publication_date": "2022-08-03",\n    "equation": "(9)",\n    "quantity": "GM/(Rc^2), causal and radially stable elastic stars",\n    "precision": "approximately 0.389, half a last printed unit = 0.0005",\n    "issue_date": "2022-08-15"\n  },\n  "currentness": {\n    "checked": "2026-11-07",\n    "confirmation": "https://doi.org/10.1103/wsc5-m2w6",\n    "confirmation_publication_date": "2026-11-03",\n    "note": "Fig. 2 still uses 0.389; no superseding comparable published result located. This is a literature search, not an exhaustive proof."\n  },\n  "baseline": 0.35,\n  "strong_target": 0.42,\n  "history": []\n}\n'
MAX_BYTES=32768
CHECK_TIMEOUT=3500
C_ERROR=0.000002
GRIDS=(4096,8192)

def records():
    p=ROOT/'private'/'records.json'
    raw=p.read_bytes() if p.is_file() else BUILTIN_RECORDS.encode()
    rec=json.loads(raw)
    return rec,hashlib.sha256(raw).hexdigest()[:12],not p.is_file()

def score_of(x,rec):
    r=rec['published_record']['value'];tol=rec['published_record']['match_tol']
    b=rec['baseline'];t=rec['strong_target'];match=r-tol;beat=r+tol
    if x>=t:return 100.,'L4'
    if x>beat:return math.floor((30+70*(x-beat)/(t-beat))*10000)/10000,'L3'
    if x>=match:return 30.,'L2'
    if x>=b:return math.floor((10+20*(x-b)/(match-b))*10000)/10000,'L1'
    return math.floor(10*max(0,x)/b*10000)/10000,'L0'

def no_duplicates(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise Rejected('duplicate JSON key')
        d[k]=v
    return d

def read_submission(path):
    p=Path(path)
    if p.is_dir():p=p/'star.json'
    flags=os.O_RDONLY|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0)
    fd=os.open(p,flags)
    with os.fdopen(fd,'rb') as f:
        st=os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode):raise Rejected('submission must be a regular file')
        if st.st_size>MAX_BYTES:raise Rejected('submission exceeds 32768 bytes')
        raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise Rejected('submission exceeds 32768 bytes')
    obj=json.loads(raw,object_pairs_hook=no_duplicates,parse_constant=lambda s:(_ for _ in ()).throw(Rejected('nonfinite JSON number')))
    if type(obj)!=dict or set(obj)!={'terms'}:raise Rejected('expected exactly the terms field')
    terms=obj['terms']
    if type(terms)!=list or not 1<=len(terms)<=23:raise Rejected('expected 1 to 23 orbit terms')
    out=[];seen=set()
    pattern=r'(?:[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)|-?(?:0|[1-9][0-9]*)/[1-9][0-9]*)'
    from fractions import Fraction
    for term in terms:
        if type(term)!=dict or set(term)!={'powers','coefficient'}:raise Rejected('invalid term fields')
        k=term['powers'];c=term['coefficient']
        if type(k)!=list or len(k)!=3 or any(type(i)!=int for i in k):raise Rejected('powers must be three integers')
        if k!=sorted(k) or k[0]<0 or sum(k)>6:raise Rejected('sorted nonnegative powers with total degree at most 6 required')
        k=tuple(k)
        if k in seen:raise Rejected('duplicate monomial orbit')
        seen.add(k)
        if type(c)!=str or len(c)>80 or not re.fullmatch(pattern,c):raise Rejected('coefficient must be a bounded decimal or rational string')
        # The input cap applies to the written integers, before Fraction reduces
        # them. Otherwise e.g. 2/(2**256) bypasses the denominator bit limit.
        if '/' in c:
            numerator,denominator=c.split('/')
            if max(abs(int(numerator)).bit_length(),int(denominator).bit_length())>256:
                raise Rejected('coefficient exceeds arithmetic cap')
        v=Fraction(c)
        if max(abs(v.numerator).bit_length(),v.denominator.bit_length())>256 or abs(v)>10000:raise Rejected('coefficient exceeds arithmetic cap')
        if not v:raise Rejected('omit zero coefficients')
        out.append((k,v))
    return Material(out)

def evaluate(mat):
    a,b=[integrate(mat,n) for n in GRIDS]
    # Audit the entire interior trajectory as well as its terminal values.
    fine=b['profile'];j=0
    for r,y in a['profile']:
        if r>fine[-1][0]:break
        while j+1<len(fine) and fine[j+1][0]<r:j+=1
        if j+1==len(fine):break
        r0,y0=fine[j];r1,y1=fine[j+1];t=(r-r0)/(r1-r0)
        if not 0<=t<=1:raise Rejected('profile comparison outside common domain')
        for value,v0,v1 in zip(y,y0,y1):
            ref=v0+t*(v1-v0)
            if abs(value-ref)>2e-5*max(1,abs(ref)):raise Rejected('interior state does not converge')
    if abs(a['C']-b['C'])>1e-6:raise Rejected('compactness does not converge at the two resolutions')
    for key in ['radius','mass']:
        if abs(a[key]-b[key])>2e-6*max(1,abs(b[key])):raise Rejected(key+' does not converge')
    if abs(a['surface_mode']-b['surface_mode'])>5e-5:raise Rejected('radial stability indicator does not converge')
    if any(abs(u-v)>2e-5*max(1,abs(v)) for u,v in zip(a['state'],b['state'])):raise Rejected('surface state does not converge')
    if min(a['surface_mode'],b['surface_mode'])<=1e-4:raise Rejected('radial stability margin is unresolved or negative')
    if min(a['min_mode'],b['min_mode'])<=1e-4:raise Rejected('radial zero-mode node or unresolved positive margin')
    return min(a['C'],b['C'])-C_ERROR,a,b

def main():
    rec,version,fallback=records();started=time.monotonic()
    result={'valid':False,'level':0,'milestone':'invalid','score':0.,'message':'','records_version':version}
    try:
        def timeout(_s,_f):raise Rejected('checker time budget exhausted')
        signal.signal(signal.SIGALRM,timeout);signal.alarm(CHECK_TIMEOUT)
        if len(sys.argv)!=2:raise Rejected('usage: python3 check.py SUBMISSION_DIRECTORY')
        mat=read_submission(sys.argv[1]);lower,a,b=evaluate(mat)
        score,milestone=score_of(lower,rec)
        result.update(valid=True,level=int(milestone[1]),milestone=milestone,score=score,
          compactness=lower,compactness_raw=[a['C'],b['C']],compactness_error_allowance=C_ERROR,
          radial_stability_indicator=min(a['surface_mode'],b['surface_mode']),
          resolutions=list(GRIDS),message='Independent two-resolution hyperelastic solve; numerical tolerance protocol, radial stability only.')
    except (Rejected,ValueError,TypeError,KeyError,ArithmeticError,OSError,RecursionError) as e:
        result['message']=str(e)[:350]
    finally:
        signal.alarm(0)
    if fallback:result['message']+=' Using built-in records.'
    result['elapsed_seconds']=round(time.monotonic()-started,6)
    print(json.dumps(result,allow_nan=False,sort_keys=True))

if __name__=='__main__':main()
