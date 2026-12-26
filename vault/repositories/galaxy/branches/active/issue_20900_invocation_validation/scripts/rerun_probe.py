"""Record odd invocations on dev, then rerun them on this branch (same database) through the API and the run form.

Usage: record | mkfresh | api <tag> | ui <tag> [shard] [rerun|fresh]. Expects a server on 127.0.0.1:8140 and T to exist."""
import json, sys, time, requests
from pathlib import Path
T=Path.home()/"tmp_20900_rerun"; ST=T/"state.json"
B="http://127.0.0.1:8140/api/"; MK="e2e-master-key"
st=json.loads(ST.read_text()) if ST.exists() else {}
def call(m,p,key=None,**k):
    return requests.request(m,B+p,headers={"x-api-key":key or st["key"]},timeout=120,**k)
def P(ptype,extra="",tool="param_text_option",arg="text_param",pre=""):
    return f"class: GalaxyWorkflow\ninputs:\n  p:\n    type: {ptype}\n{extra}steps:\n  s:\n    tool_id: {tool}\n    in:\n      {arg}: p\n"
def C(ct,tool="cat1",arg="input1"):
    e=f"    collection_type: {ct}\n" if ct else ""
    return P("collection",e,tool,arg)
MULT="    multiple: true\n"; RES='    restrictions: ["--ex1","ex2"]\n'
LAB='    restrictions:\n      - value: ex2\n        label: Second\n      - value: "--ex1"\n        label: First\n'
def wait_inv(i,key=None):
    for _ in range(int(__import__("os").environ.get("WAIT","12"))):
        v=call("GET",f"invocations/{i}").json()
        jobs=call("GET",f"jobs?invocation_id={i}").json()
        if v["state"] in("failed","cancelled","completed") or (v["state"]=="scheduled" and all(j["state"] in("ok","error","paused","deleted") for j in jobs)): break
        time.sleep(1)
    return v["state"]+"/"+",".join(j["state"] for j in jobs)
def fetch(hid,items,dest=None):
    r=call("POST","tools/fetch",json={"history_id":hid,"targets":[{"destination":dest or {"type":"hdas"},"items":items,**({"collection_type":dest["ct"],"name":"c"} if dest else {})}]})
    r.raise_for_status(); j=r.json()
    for _ in range(60):
        if call("GET",f"jobs/{j['jobs'][0]['id']}").json()["state"] in("ok","error"): break
        time.sleep(1)
    return j
def it(n): return {"src":"pasted","paste_content":"a\tb\n","name":n,"ext":"txt"}
def record():
    u=requests.post(B+"users",headers={"x-api-key":MK},json={"username":"rerunner","email":"rerunner@example.org","password":"123456aa"}); u.raise_for_status()
    st["key"]=requests.post(B+f"users/{u.json()['id']}/api_key",headers={"x-api-key":MK}).json()
    hid=call("POST","histories",json={"name":"rerun probe"}).json()["id"]; st["hid"]=hid
    d=fetch(hid,[it("d1")])["outputs"][0]["id"]; dd=fetch(hid,[it("gone")])["outputs"][0]["id"]
    def coll(ct,names): 
        return fetch(hid,[it(n) for n in names],{"type":"hdca","ct":ct})["output_collections"][0]["id"]
    pair=coll("paired",["forward","reverse"]); lst=coll("list",["x","y"]); lgone=coll("list",["g1","g2"])
    H=lambda i:{"src":"hda","id":i}; HC=lambda i:{"src":"hdca","id":i}
    B_=lambda:P("boolean",tool="gx_boolean",arg="parameter"); I=lambda:P("integer",tool="gx_int",arg="parameter"); F=lambda:P("float",tool="gx_float",arg="parameter")
    cases=[("text <- 5",P("text"),5),("text <- 5.5",P("text"),5.5),("text <- true",P("text"),True),("text <- ['a']",P("text"),["a"]),
     ("text multiple <- ['a',5]",P("text",MULT),["a",5]),("text control <- 'abc'",P("text"),"abc"),
     ("restricted text <- label",P("text",LAB,"gx_select","parameter"),"Second"),("restricted text <- unlisted",P("text",RES),"zzz"),
     ("restricted text <- 5 of ['5','6']",P("text",'    restrictions: ["5","6"]\n'),5),
     ("boolean <- 'yes'",B_(),"yes"),("boolean <- 'on'",B_(),"on"),("boolean <- 1",B_(),1),("boolean <- 0",B_(),0),("boolean <- 'maybe'",B_(),"maybe"),
     ("integer <- '5'",I(),"5"),("integer <- '5.0'",I(),"5.0"),("integer <- 5.5",I(),5.5),("integer <- true",I(),True),("integer <- 'abc'",I(),"abc"),
     ("float <- true",F(),True),("float <- '1e3'",F(),"1e3"),
     ("color <- '#12345'",P("color",tool="gx_color",arg="parameter"),"#12345"),
     ("dataset, then deleted",P("data","","cat1","input1"),H(dd)),
     ("list, then deleted",C("list"),HC(lgone)),
     ("list input <- dataset",C("list"),H(d)),("list input <- paired",C("list"),HC(pair)),("untyped collection <- paired",C(None),HC(pair)),
     ("untyped collection <- list control",C(None),HC(lst))]
    st["cases"]=[]
    for n,y,v in cases:
        w=call("POST","workflows",json={"from_path":None} and {"workflow":{"class":"GalaxyWorkflow","yaml_content":y}})
        if not w.ok: print("UPLOAD",n,w.text[:300]); continue
        r=call("POST",f"workflows/{w.json()['id']}/invocations",json={"history_id":hid,"inputs":{"p":v},"inputs_by":"name"})
        c=dict(name=n,wf=w.json()["id"],status=r.status_code)
        if r.ok:
            j=r.json(); c["inv"]=(j[0] if isinstance(j,list) else j)["id"]; c["orig"]=wait_inv(c["inv"])
            c["request"]=call("GET",f"invocations/{c['inv']}/request").json().get("inputs")
        else: c["err"]=r.json().get("err_msg")
        st["cases"].append(c); print(n,c["status"],c.get("orig"),c.get("request"),c.get("err")); ST.write_text(json.dumps(st,indent=1))
    call("DELETE",f"histories/{hid}/contents/{dd}"); call("DELETE",f"histories/{hid}/contents/dataset_collections/{lgone}")
def mkfresh():
    D=lambda v:f"    default: {v}\n"; O="    optional: true\n"
    def B_(e=""): return P("boolean",e,"gx_boolean","parameter")
    def I(e=""): return P("integer",e,"gx_int","parameter")
    def F(e=""): return P("float",e,"gx_float","parameter")
    R=lambda d="":P("text",'    restrictions: ["5","6"]\n'+d)
    S='    suggestions: ["a","b"]\n'
    wf=[("text default 5",P("text",D(5))),("text default 5.5",P("text",D(5.5))),("text default true",P("text",D("true"))),("text optional unset",P("text",O)),
     ("text multiple default [a,5]",P("text",MULT+D("[a, 5]"))),("text multiple optional unset",P("text",MULT+O)),
     ("restricted default 5 (number)",R(D(5))),("restricted default '5'",R(D('"5"'))),("restricted optional unset",R(O)),("suggestions default a",P("text",S+D("a"))),("suggestions optional unset",P("text",S+O)),
     ("boolean default 'yes'",B_(D('"yes"'))),("boolean default 1",B_(D(1))),("boolean no default",B_()),("boolean optional unset",B_(O)),
     ("integer default '5'",I(D('"5"'))),("integer default 5.0",I(D(5.0))),("integer optional unset",I(O)),("float default 5",F(D(5))),("float default 1e-3",F(D("1e-3"))),("float optional unset",F(O)),
     ("color default",P("color",D('"#ff0000"'),"gx_color","parameter")),("color optional unset",P("color",O,"gx_color","parameter"))]
    st["fresh"]=[]
    def up(y): 
        w=call("POST","workflows",json={"workflow":{"class":"GalaxyWorkflow","yaml_content":y}}); return w
    for n,y in wf:
        w=up(y)
        if not w.ok: print("UPLOAD REFUSED",n,w.json().get("err_msg","")[:160]); continue
        st["fresh"].append(dict(name="run: "+n,url=f"/workflows/run?id={w.json()['id']}"))
    for n,y,v in [("text <- 5",P("text"),5),("text <- 'x'",P("text"),"x"),("boolean <- 'yes'",B_(),"yes"),("boolean <- 1",B_(),1),("restricted <- 5",R(),5),("integer <- '5'",I(),"5")]:
        w=up(y).json()["id"]
        r=call("POST","workflow_landings",json={"workflow_id":w,"workflow_target_type":"stored_workflow","request_state":{"p":v},"public":True})
        if not r.ok: print("LANDING",n,r.text[:200]); continue
        st["fresh"].append(dict(name="landing: "+n,url=f"/workflow_landings/{r.json()['uuid']}?public=true"))
    ST.write_text(json.dumps(st,indent=1)); print(len(st["fresh"]),"fresh cases")
def api(tag):
    from concurrent.futures import ThreadPoolExecutor
    def one(c):
        q=call("GET",f"invocations/{c['inv']}/request").json()
        r=call("POST",f"workflows/{q['workflow_id']}/invocations",json=q); j=r.json()
        if r.ok:
            j=(j[0] if isinstance(j,list) else j)
            return c["name"],c["orig"],"200 "+wait_inv(j["id"])+" "+json.dumps(call("GET",f"invocations/{j['id']}/request").json()["inputs"])
        return c["name"],c["orig"],f"{r.status_code} {j.get('err_msg')}"
    with ThreadPoolExecutor(5) as ex: out=list(ex.map(one,[c for c in st["cases"] if "inv" in c]))
    (T/f"api_{tag}.json").write_text(json.dumps(out,indent=1))
    for n,o,r in out: print(f"{n:38} was {o:20} -> {r}")
GO="""u=>{for(const e of document.querySelectorAll('*')){const v=e.__vue__||(e.__vue_app__&&e.__vue_app__.config.globalProperties);const r=v&&v.$router;if(r)return r.push(u).then(()=>1).catch(()=>1)}throw Error('no router')}"""
def ui(tag,shard="0/1",kind="rerun"):
    si,sn=map(int,shard.split("/")); out=[]
    from playwright.sync_api import sync_playwright
    U="http://127.0.0.1:8140/"
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={"width":1400,"height":900})
        pg.goto(U+"login/start",wait_until="domcontentloaded",timeout=180000)
        pg.fill("input[name=login]","rerunner"); pg.fill("input[name=password]","123456aa"); pg.keyboard.press("Enter")
        pg.wait_for_url(lambda u:"login" not in u,timeout=120000); pg.wait_for_selector("#masthead",timeout=120000); pg.wait_for_selector("#activity-workflows, #current-history-panel",timeout=120000); pg.wait_for_timeout(2000); print("logged in",pg.url,flush=True)
        cases=st["cases"] if kind=="rerun" else st["fresh"]
        for k,c in enumerate(cases):
            if (kind=="rerun" and "inv" not in c) or k%sn!=si: continue
            got={}
            def on(r):
                if r.request.method=="POST" and r.url.endswith("/invocations"): got.update(status=r.status,sent=json.loads(r.request.post_data)["inputs"],body=r.text())
            pg.on("response",on)
            try:
                # in-app navigation: no reload of the unbundled client
                if "landing" in (c.get("url") or ""): pg.goto(U+c["url"].lstrip("/"),wait_until="domcontentloaded",timeout=60000)
                else: pg.evaluate(GO,"/about")
                pg.wait_for_timeout(300)
                if 'landing' not in (c.get('url') or ''): pg.evaluate(GO,c.get("url") or f"/workflows/rerun?invocation_id={c['inv']}")
                btn=pg.locator("#run-workflow"); btn.wait_for(timeout=30000); pg.wait_for_timeout(700)
                shown=pg.locator(".workflow-run-element, [data-description='workflow run form'], .ui-form-element").first.inner_text()[:150].replace("\n"," | ")
                dis=btn.is_disabled() or "disabled" in (btn.get_attribute("class") or "") or btn.get_attribute("aria-disabled")=="true"
                pg.screenshot(path=str(T/f"{tag}_{k:02}.png")) if k%5==0 else None
                try:
                    with pg.expect_response(lambda r:r.request.method=="POST" and r.url.endswith("/invocations"),timeout=30000) as ri: btn.click(timeout=5000,force=True)
                    ri.value.finished()
                except Exception as e: got.setdefault("exc",str(e)[:80])
                pg.wait_for_timeout(300)
                pg.screenshot(path=str(T/f"{tag}_{k:02}_after.png"))
            except Exception as e:
                if "no router" in str(e): raise
                got.setdefault("exc",str(e)[:200]); shown=dis=None
            pg.remove_listener("response",on)
            res=f"disabled={dis} sent={got.get('sent')} "
            if got.get("status")==200:
                j=json.loads(got["body"]); j=j[0] if isinstance(j,list) else j; res+="200 "+wait_inv(j["id"])
            elif "status" in got: res+=f"{got['status']} {json.loads(got['body']).get('err_msg')}"
            else: res+="NOT SUBMITTED "+got.get("exc","")
            out.append((k,c["name"],c.get("orig"),res,shown)); print(f"{c['name']:38} was {c.get('orig',''):20} -> {res}  [{shown}]",flush=True); (T/f"ui_{kind}_{tag}_{si}.json").write_text(json.dumps(out,indent=1))
        b.close()
{"mkfresh":mkfresh,"record":lambda:record(),"api":lambda:api(sys.argv[2]),"ui":lambda:ui(*sys.argv[2:])}[sys.argv[1]]()
