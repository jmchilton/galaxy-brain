# usage: python count_iwc_inputs.py <iwc clone>. Counts workflows whose required inputs can start on the same item.
import json,subprocess,sys
repo=sys.argv[1]
ref='origin/HEAD'
g=lambda *a: subprocess.run(['git','-C',repo,*a],capture_output=True,text=True).stdout
try_ref=g('rev-parse',ref).strip()
print('commit',try_ref)
files=[f for f in g('ls-tree','-r','--name-only',try_ref,'workflows').splitlines() if f.endswith('.ga')]
def state(s):
    st=s.get('tool_state') or '{}'
    return json.loads(st) if isinstance(st,str) else st
def fmts(st):
    f=st.get('format')
    if not f: return None
    if isinstance(f,str): f=[x.strip() for x in f.split(',')]
    return frozenset(f)
tot=0;multi=0;shared=0;unres=0;labels=[];tagged=0;same_coll=0; none_single=0
for f in files:
    w=json.loads(g('show',f'{try_ref}:{f}')); tot+=1
    D=[];C=[]
    for s in w['steps'].values():
        st=state(s)
        if st.get('optional') in (True,'true'): continue
        lab=s.get('label')
        if s['type']=='data_input': D.append((lab,fmts(st),st.get('tag')))
        if s['type']=='data_collection_input': C.append((lab,fmts(st),st.get('collection_type'),st.get('tag')))
    tagged+=any(x[-1] for x in D+C)
    if len(D)>=2 or len(C)>=2: multi+=1
    same=[(a[0],b[0],sorted(a[1])) for i,a in enumerate(D) for b in D[i+1:] if a[1] and b[1] and a[1]&b[1]]
    un=[(a[0],b[0]) for i,a in enumerate(D) for b in D[i+1:] if not a[1] or not b[1]]
    sc=[(a[0],b[0],a[2]) for i,a in enumerate(C) for b in C[i+1:] if a[2]==b[2] and (not a[1] or not b[1] or a[1]&b[1])]
    if same: shared+=1; labels.append((f.split('/')[-1],same[:3]))
    if sc: same_coll+=1; labels.append((f.split('/')[-1],'COLL',sc[:2]))
    if un and not same: unres+=1
print('workflows',tot,'with >=2 required dataset or >=2 collection inputs',multi,'| two dataset inputs share a declared format',shared,'| two collection inputs same type & fitting format',same_coll,'| dataset pair without declared format (only)',unres,'| any tag',tagged)
for l in labels: print(l)
one=0
for f in files:
    w=json.loads(g('show',f'{try_ref}:{f}'))
    n=[s for s in w['steps'].values() if s['type'] in ('data_input','data_collection_input') and state(s).get('optional') not in (True,'true')]
    one+=len(n)==1
print('exactly one required dataset or collection input',one)
