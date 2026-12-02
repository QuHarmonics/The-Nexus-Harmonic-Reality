from importlib.machinery import SourceFileLoader
from hashlib import sha256
from pathlib import Path
m=SourceFileLoader('ccw','/mnt/data/NEXUS_CCw_16cycle_audit.py').load_module()
def pred(s):
 x=int(s,2);n=len(s)
 for d in range(1,6):
  y=format(x-d,f'0{n}b')
  if m.is_rep(y):return y,d
 raise ValueError('gap >5')
def chain(n):
 w='0'*(n-5)+'10111'; out=[];seen=set()
 while w not in seen:
  seen.add(w);p,d=pred(w);out.append((w,d));w=m.psi(p)
 return out,w
# Symbolic templates are extracted from a fixed, specified seed route at n=18, not from candidate search.
import re
base,_=chain(18)
templates=[]
for w,d in base:
 runs=list(re.finditer(r'0+|1+',w)); run=max(runs,key=lambda x:len(x.group()))
 a,b=w[:run.start()],w[run.end():]; bit=run.group()[0]; c=len(a)+len(b)
 templates.append((a,bit,c,b,d))
seal='CCw 28-cycle fixed-seed symbolic route, 28 rows, no candidate search.\n'+'\n'.join(f'{i:02d} {a}|{bit}^(n-{c})|{b} gap={d}' for i,(a,bit,c,b,d) in enumerate(templates))+'\nreturn W28[0]; check every predecessor and skipped integer, psi, inverse, uniqueness.\n'
p=Path('/mnt/data/NEXUS_CCw_28cycle_predata_seal.txt');p.write_text(seal)
print('seal',sha256(p.read_bytes()).hexdigest())
def word(t,n):
 a,bit,c,b,d=t
 assert n>=c
 return a+bit*(n-c)+b
for n in [10,11,12,13,14,18,19,22,31,37,64]:
 ws=[word(t,n) for t in templates]
 assert len(set(ws))==28 and all(len(w)==n and m.is_rep(w) for w in ws),(n,'rep')
 for i,w in enumerate(ws):
  p,d=pred(w)
  assert d==templates[i][-1],(n,i,d,templates[i][-1])
  assert m.psi(p)==ws[(i+1)%28],(n,i,'forward')
  assert m.psi(ws[(i+1)%28])==p,(n,i,'inverse')
 print('RUNS n',n,'28 edges')
