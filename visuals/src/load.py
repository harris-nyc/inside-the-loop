import csv,gzip,json,re,collections as C
from pathlib import Path
D=str(Path(__file__).resolve().parents[2]/'data')+'/'
rd=lambda f:csv.DictReader(gzip.open(D+f,'rt'))
jl=lambda f:map(json.loads,gzip.open(D+f,'rt'))
M=C.defaultdict(dict);B=C.defaultdict(dict);T=C.defaultdict(dict)
for r in rd('answers_main.csv.gz'): M[r['id']][int(r['loops'])]=r
for r in rd('answers_benchmarks.csv.gz'): B[r['id']][int(r['loops'])]=r
for r in rd('answers_thinking.csv.gz'): T[r['id']][int(r['loops'])]=(int(r['correct']),int(r['output_tokens']),int(r['hit_16384_token_limit']),r['subject'])
Q={q['id']:q for q in jl('questions_main.jsonl.gz')};QB={q['id']:q for q in jl('questions_benchmarks.jsonl.gz')}
def cell(t,f,k): return [i for i,v in M.items() if v[1]['task']==t and v[1]['format']==f and int(v[1]['steps'])==k]
ok=lambda R,i,p:int(R[i][p]['correct'])
n=lambda R,ids,p:sum(ok(R,i,p) for i in ids)
L=[1,2,3,4,5,6,8,10,16]
mp=[i for i in B if i.startswith('mmlupro')]
