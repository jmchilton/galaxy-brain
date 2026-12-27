import sys, json, itertools, random, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[1])
import head_test_map_over as t
from galaxy.util.bunch import Bunch
from galaxy.workflow.map_over import MapOverPlanner
from galaxy.exceptions import MessageException
import galaxy.model as m
F=t.TYPE_DESCRIPTION_FACTORY
def mk(ty,sizes):
    head,_,rest=ty.partition(":")
    n=sizes[0]
    ids={"paired":["forward","reverse"] if n else [],"paired_or_unpaired":["forward","reverse"] if n==2 else ["unpaired"] if n else []}.get(head,[f"i{i}" for i in range(n)])
    return {i:(mk(rest,sizes[1:]) if rest else None) for i in ids}
def desc(e):
    p=[]
    while e is not None:
        p.append(e.element_identifier); e=None
    return p[0]
def run(fn):
    try: return fn()
    except MessageException as e: return "MSG "+str(e)
    except Exception as e: return "BARE"
def res(r):
    if r is None: return "None"
    s=str(r.structure)
    return s+" | "+str([({k:(v.element_identifier, v.collection.collection_type) for k,v in e.items()},w) for e,w in r.slice_collections()])
types=["list","paired","paired_or_unpaired","list:list","list:paired","list:paired_or_unpaired","list:list:paired","list:list:list","list:list:paired_or_unpaired","list:list:list:list","sample_sheet","sample_sheet:paired"]
data={}
for ty in types:
    d=ty.count(":")+1
    for name,s in {"n1":[1]*d,"n2":[2]*d,"e":[0]*d,"inner_e":[1]*(d-1)+[0]}.items(): data[f"{ty}/{name}"]=t._hdca(ty,mk(ty,s))
def dce(ty,n):
    return m.DatasetCollectionElement(collection=t._collection("list",{}),element=t._collection(ty,mk(ty,[n]*(ty.count(":")+1))),element_identifier="p",element_index=0)
for ty in ["list","list:paired","paired"]: data[f"dce {ty}"]=dce(ty,2)
D=lambda n,kind="dataset",mult=False,types=None,single=None:t.InputDescription(name=n,label=n,input_type=kind,multiple=mult,**({"collection_types":types} if types else {}),**({"collection_type":single} if single else {}))
kinds={"data":lambda n:D(n),"multi":lambda n:D(n,mult=True)}
for c in ["list","paired","paired_or_unpaired","list:paired","list:list","list:paired_or_unpaired"]: kinds["coll "+c]=(lambda c:lambda n:D(n,"dataset_collection",types=[c]))(c)
kinds["subwf list"]=lambda n:D(n,"dataset_collection",single="list")
kinds["subwf none"]=lambda n:D(n,"dataset_collection")
cm=Bunch(collection_type_descriptions=F,match_collections=lambda x:t.MatchingCollections.for_collections(x,F))
def plan(outer,ins):
    dd={d["name"]:h for d,h in ins}
    p=Bunch(subworkflow_structure=outer.structure if outer else None,subworkflow_collection_info=outer,when_values=None,replacement_for_input=lambda tr,s,d:dd[d["name"]])
    return run(lambda:res(MapOverPlanner(Bunch(app=Bunch(dataset_collection_manager=cm))).plan_map_over(p,m.WorkflowStep(),[d for d,_ in ins])))
out={}
subs=["","list","paired","single_datasets","list:paired","paired_or_unpaired","list:list"]
# direct matching, pairs, with subcollection types and unlinked
keys=list(data)
rnd=random.Random(3)
def match(items):
    c=t.CollectionsToMatch()
    for i,(k,s,l) in enumerate(items): c.add(f"i{i}",data[k],subcollection_type=s or None,linked=l)
    r=t.MatchingCollections.for_collections(c,F)
    if any(l for _,_,l in items): return res(r)
    return str(r.structure)
for k in keys:
    for s in subs: out[f"M {k}|{s}"]=run(lambda:match([(k,s,True)]))
for _ in range(12000):
    it=[(rnd.choice(keys),rnd.choice(subs+["","" ]),rnd.random()<.85) for _ in range(rnd.choice([2,2,3]))]
    out[f"M {it}"]=run(lambda:match(it))
outers=[None]+[(k,s) for k in keys for s in subs]
for _ in range(25000):
    o=rnd.choice(outers) if rnd.random()<.9 else None
    O=None
    if o:
        try:
            c=t.CollectionsToMatch(); c.add("x",data[o[0]],subcollection_type=o[1] or None); O=t.MatchingCollections.for_collections(c,F); assert type(O.structure).__name__=="Tree"
        except Exception: continue
    ins=[]
    for n in "ab"[:rnd.choice([1,2,2])]:
        ins.append((rnd.choice(list(kinds)), o[0] if o and rnd.random()<.5 else rnd.choice(keys)))
    out[f"P outer={o} {ins}"]=plan(O,[(kinds[k]("ab"[i]),data[h]) for i,(k,h) in enumerate(ins)])
json.dump(out,open(sys.argv[2],"w"))
print(len(out))
