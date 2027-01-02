"""What the run forms and tool forms do with a chosen dataset after the history changes, in a real browser.

    python reproduce_browser.py NAME GALAXY_PORT VITE_PORT [scenario,scenario]

Needs a Galaxy with test/functional/tools/sample_tool_conf.xml and master API key "e2e-master-key", and a client on
VITE_PORT. Use NAME 26.0 for that release, whose inputs have no data-label. Prints one line per scenario.
Screenshots and results go to $OUT (default: ./out).
"""

import json, os, re, sys, time, uuid, requests
from playwright.sync_api import sync_playwright

NAME, GP, VP = sys.argv[1], sys.argv[2], sys.argv[3]
API = f"http://127.0.0.1:{GP}/api"
WEB = f"http://localhost:{VP}"
OUT = os.environ.get("OUT", "out")
SHOTS = f"{OUT}/shots/{NAME}"
os.makedirs(SHOTS, exist_ok=True)
MK = {"x-api-key": "e2e-master-key"}


def must(r):
    assert r.status_code < 300, (r.status_code, r.text[:600])
    return r.json() if r.text else None


class Env:
    def __init__(self):
        u = uuid.uuid4().hex[:8]
        self.email = f"u{u}@example.org"
        self.pw = "testpass1"
        usr = must(
            requests.post(f"{API}/users", headers=MK, json=dict(username=f"u{u}", email=self.email, password=self.pw))
        )
        self.key = must(requests.post(f"{API}/users/{usr['id']}/api_key", headers=MK))
        self.h = {"x-api-key": self.key}

    def get(self, p, **k):
        return must(requests.get(f"{API}/{p}", headers=self.h, params=k))

    def post(self, p, d):
        return must(requests.post(f"{API}/{p}", headers=self.h, json=d))

    def put(self, p, d):
        return must(requests.put(f"{API}/{p}", headers=self.h, json=d))

    def delete(self, p):
        return must(requests.delete(f"{API}/{p}", headers=self.h))

    def history(self, name):
        return self.post("histories", {"name": name})["id"]

    def upload(self, h, items, wait=True):
        els = [dict(src="pasted", paste_content=c, name=n, ext=e, to_posix_lines=True) for n, c, e in items]
        r = self.post("tools/fetch", dict(history_id=h, targets=[dict(destination={"type": "hdas"}, elements=els)]))
        if wait:
            self.wait(h)
        return r["outputs"]

    def wait(self, h, t=240):
        for _ in range(t):
            jobs = self.get("jobs", history_id=h)
            if (
                jobs
                and all(j["state"] in ("ok", "error", "paused", "deleted") for j in jobs)
                and self.get(f"histories/{h}")["state"] != "running"
            ):
                return
            time.sleep(1)
        raise Exception("timeout")

    def contents(self, h):
        return self.get(f"histories/{h}/contents", v="dev", limit=500, order="hid-asc", view="summary")

    def workflow(self, y):
        return self.post("workflows", {"workflow": {"class": "GalaxyWorkflow", "yaml_content": y}})["id"]

    def many(self, h, n=60, ext="txt"):
        self.upload(h, [(f"sample_{i:02d}.{ext}", f"sample {i}\n", ext) for i in range(1, n + 1)])
        return {c["hid"]: c for c in self.contents(h)}


class UI:
    def __init__(self, pw, env):
        self.b = pw.chromium.launch()
        self.env = env
        self.p = self.b.new_page(viewport=dict(width=1400, height=900))
        self.p.set_default_timeout(40000)
        self.p.goto(f"{WEB}/login/start", timeout=180000)
        self.p.fill("input[name=login]", env.email)
        self.p.fill("input[name=password]", env.pw)
        self.p.click("button[name=login]")
        self.p.wait_for_selector("#masthead >> nth=0")
        self.p.wait_for_timeout(3000)
        self.runs = 0
        self.builds = 0
        self.p.on("response", self._resp)

    def _resp(self, r):
        if "/download?style=run" in r.url or "download" in r.url and "style=run" in r.url:
            self.runs += 1
        if r.url.endswith("/build"):
            self.builds += 1

    def use(self, h):
        r = self.p.request.put(f"{WEB}/history/set_as_current?id={h}")
        if not r.ok:
            r = self.p.request.get(f"{WEB}/history/set_as_current?id={h}")
        assert r.ok, r.status

    def go(self, path):
        self.p.goto(f"{WEB}{path}", timeout=120000)

    def box(self, label):
        return (
            self.p.locator(f".ui-form-element:has(.multiselect)").first
            if NAME == "26.0"
            else self.p.locator(f'[data-label="{label}"]').first
        )

    def value(self, box):
        s = box.locator(".multiselect__single")
        t = box.locator(".multiselect__tag")
        pl = box.locator(".multiselect__placeholder")
        if t.count():
            return [x.strip() for x in t.all_inner_texts()]
        if s.count():
            return s.first.inner_text().strip()
        if pl.count():
            return f"<{pl.first.inner_text().strip()}>"
        return None

    def pick(self, box, text, search=True):
        box.locator(".multiselect").first.click()
        if search:
            box.locator(".multiselect input").first.fill(text)
        opt = box.locator(".multiselect__option", has_text=text).first
        if not search:
            for _ in range(20):
                if opt.count():
                    break
                box.locator(".multiselect__content-wrapper").first.evaluate("e => e.scrollTo(0, e.scrollHeight)")
                self.p.wait_for_timeout(700)
        opt.click()
        self.p.wait_for_timeout(800)

    def pick_trace(self, box, text):
        """Pick, then note each value the input shows over 4 s"""
        box.evaluate(
            """e => { window.__t = []; const f = () => { const s = e.querySelector('.multiselect__single'); const v = s ? s.innerText.trim() : null; if (v && window.__t[window.__t.length-1] !== v) window.__t.push(v); }; f(); window.__i = setInterval(f, 10); }"""
        )
        self.pick(box, text)
        self.p.wait_for_timeout(4000)
        return self.p.evaluate("() => { clearInterval(window.__i); return window.__t; }")

    def change(self, h, what="runs", name="other_job_output.txt", ext="txt", content="new data\n"):
        n = getattr(self, what)
        self.env.upload(h, [(name, content, ext)])
        self.settle(what, n)

    def settle(self, what, n):
        for _ in range(60):
            if getattr(self, what) > n:
                break
            self.p.wait_for_timeout(500)
        else:
            print("   !! no reload seen")
        last = -1
        while last != getattr(self, what):
            last = getattr(self, what)
            self.p.wait_for_timeout(4500)

    def shot(self, n):
        self.p.screenshot(path=f"{SHOTS}/{n}.png")


RES = {}


def rec(k, **v):
    RES[k] = v
    print(k, json.dumps(v))
    json.dump(RES, open(f"{OUT}/result_{NAME}.json", "w"), indent=1)


WF1 = """
class: GalaxyWorkflow
inputs:
  reads: {type: data, format: [txt]}
steps:
  cat:
    tool_id: cat
    in: {input1: reads}
"""
WFOPT = WF1.replace("format: [txt]}", "format: [txt], optional: true}").replace(
    "tool_id: cat", "tool_id: expression_pick_larger_file"
)
WFC = """
class: GalaxyWorkflow
inputs:
  samples: {type: collection, collection_type: list}
steps:
  cat:
    tool_id: cat
    in: {input1: samples}
"""
WFT = """
class: GalaxyWorkflow
inputs:
  table: {type: data, format: [tabular]}
steps:
  cat:
    tool_id: cat
    in: {input1: table}
"""
WFOPEN = """
class: GalaxyWorkflow
inputs:
  reads: {type: data, format: [txt]}
steps:
  cat:
    tool_id: cat
    in: {input1: reads}
  other:
    tool_id: cat1
    state: {}
"""


def openwf(ui, wf, label):
    ui.go(f"/workflows/run?id={wf}")
    b = ui.box(label)
    b.locator(".multiselect").first.wait_for()
    ui.p.wait_for_timeout(1500)
    return b


def many_lists(env, h, hda, n=55):
    for i in range(1, n + 1):
        env.post(
            "dataset_collections",
            dict(
                history_id=h,
                type="dataset_collection",
                instance_type="history",
                collection_type="list",
                name=f"list_{i:02d}",
                element_identifiers=[dict(name="e", src="hda", id=hda)],
            ),
        )


def add_list(env, h, hda, name="list_new"):
    env.post(
        "dataset_collections",
        dict(
            history_id=h,
            collection_type="list",
            instance_type="history",
            name=name,
            element_identifiers=[dict(name="e", src="hda", id=hda)],
        ),
    )


def simple_search(env, ui, H):
    h, by = H
    b = openwf(ui, env.workflow(WF1), "reads")
    s = ui.value(b)
    ui.pick(b, "sample_05")
    a = ui.value(b)
    ui.shot("simple_1_chosen")
    ui.change(h)
    z = ui.value(b)
    ui.shot("simple_2_after_job")
    ui.p.click("#run-workflow")
    ui.p.wait_for_url("**/invocations/**", timeout=60000)
    inv = env.get(f"invocations/{env.get('invocations', history_id=h)[0]['id']}")
    used = [env.get(f"histories/{h}/contents/{i['id']}")["name"] for i in inv["inputs"].values()]
    rec("simple_search", start=s, chosen=a, after_change=z, ran_with=used)


def simple_dropped(env, ui, H):
    """dragged from the history instead of picked, then deleted"""
    h = env.history("dropped")
    by = env.many(h, 60)
    ui.use(h)
    b = openwf(ui, env.workflow(WF1), "reads")
    ui.p.fill('input[placeholder="search datasets"]', "sample_05")
    ui.p.wait_for_timeout(3000)
    ui.p.locator(".history-index .content-item").first.drag_to(b.locator(".multiselect").first)
    ui.p.wait_for_timeout(1500)
    a = ui.value(b)
    ui.change(h)
    z = ui.value(b)
    n = ui.runs
    env.delete(f"histories/{h}/contents/{by[5]['id']}")
    ui.settle("runs", n)
    rec("simple_dropped", dropped=a, after_change=z, after_delete=ui.value(b))


def tool_form_deleted(env, ui, H):
    h, by = H
    ui.go("/?tool_id=cat1")
    b = ui.p.locator('[id="form-element-input1"]')
    b.locator(".multiselect").first.wait_for()
    ui.p.wait_for_timeout(1500)
    ui.pick(b, "sample_07")
    ui.p.wait_for_timeout(2500)
    a = ui.value(b)
    n = ui.builds
    env.delete(f"histories/{h}/contents/{by[7]['id']}")
    ui.settle("builds", n)
    z = ui.value(b)
    ui.shot("tool_form_deleted")
    rec("tool_form_deleted", chosen=a, after_delete=z)


def simple_scroll(env, ui, H):
    h, by = H
    b = openwf(ui, env.workflow(WF1), "reads")
    ui.pick(b, "sample_05", search=False)
    a = ui.value(b)
    ui.change(h)
    rec("simple_scroll", chosen=a, after_change=ui.value(b))


def simple_onpage(env, ui, H):
    h, by = H
    b = openwf(ui, env.workflow(WF1), "reads")
    ui.pick(b, "sample_55")
    a = ui.value(b)
    ui.change(h)
    rec("simple_onpage", chosen=a, after_change=ui.value(b))


def simple_pushed_off(env, ui, H):
    """chosen on page one, then pushed off it by new datasets"""
    h = env.history("pushed")
    env.many(h, 48)
    ui.use(h)
    b = openwf(ui, env.workflow(WF1), "reads")
    ui.pick(b, "sample_01")
    a = ui.value(b)
    n = ui.runs
    env.upload(h, [(f"out_{i}.txt", "x\n", "txt") for i in range(5)])
    ui.settle("runs", n)
    rec("simple_pushed_off", chosen=a, after_change=ui.value(b))


def simple_multi(env, ui, H):
    h, by = H
    b = openwf(ui, env.workflow(WF1), "reads")
    b.locator(
        '[title*="Multiple datasets"], [data-original-title*="Multiple datasets"], button[aria-label*="Multiple"]'
    ).first.click()
    ui.p.wait_for_timeout(1500)
    b.locator(".multiselect__select").first.click()
    for t in ("sample_05", "sample_06", "sample_58"):
        b.locator(".multiselect input").first.fill(t)
        b.locator(".multiselect__option", has_text=t).first.click()
        ui.p.wait_for_timeout(1200)
    ui.p.keyboard.press("Escape")
    ui.p.mouse.click(700, 800)
    ui.p.wait_for_timeout(500)
    a = ui.value(b)
    ui.shot("multi_1")
    ui.change(h)
    z = ui.value(b)
    ui.shot("multi_2")
    rec("simple_multi", chosen=a, after_change=z)


def simple_optional(env, ui, H):
    h, by = H
    b = openwf(ui, env.workflow(WFOPT), "reads")
    s = ui.value(b)
    ui.pick(b, "sample_05")
    a = ui.value(b)
    ui.change(h)
    z = ui.value(b)
    ui.shot("optional_2")
    rec("simple_optional", start=s, chosen=a, after_change=z)


def simple_deleted(env, ui, H):
    h, by = H
    b = openwf(ui, env.workflow(WF1), "reads")
    ui.pick(b, "sample_50")
    a = ui.value(b)
    n = ui.runs
    env.delete(f"histories/{h}/contents/{by[50]['id']}")
    ui.settle("runs", n)
    rec("simple_deleted_onpage", chosen=a, after_delete=ui.value(b))


def simple_failed(env, ui, H):
    """the chosen dataset's job is still running, then fails"""
    h = env.history("failed")
    env.upload(h, [("older.txt", "x\n", "txt")])
    wf = env.workflow(WF1)
    ui.use(h)
    env.post("tools", dict(history_id=h, tool_id="job_properties", inputs=dict(sleepsecs=45, failbool="true")))
    env.upload(h, [("newest.txt", "x\n", "txt")], wait=False)
    b = openwf(ui, wf, "reads")
    ui.p.wait_for_timeout(6000)
    ui.pick(b, "Test Job Properties")
    a = ui.value(b)
    ui.shot("failed_1")
    env.wait(h)
    ui.p.wait_for_timeout(9000)
    ui.shot("failed_2")
    states = {f"{c['hid']}: {c['name']}": c.get("state") for c in env.contents(h) if c.get("state")}
    rec("simple_failed", chosen=a, after_failure=ui.value(b), states=states)


def simple_hidden(env, ui, H):
    h, by = H
    b = openwf(ui, env.workflow(WF1), "reads")
    ui.pick(b, "sample_49")
    a = ui.value(b)
    n = ui.runs
    env.put(f"histories/{h}/contents/{by[49]['id']}", {"visible": False})
    ui.settle("runs", n)
    rec("simple_hidden_onpage", chosen=a, after_hide=ui.value(b))


def expanded(env, ui, H):
    h, by = H
    openwf(ui, env.workflow(WF1), "reads")
    ui.p.click(".workflow-run-settings")
    ui.p.click(".workflow-expand-form-link")
    b = ui.p.locator('[step-label="reads"]').first
    b.locator(".multiselect").first.wait_for()
    ui.pick(b, "sample_05")
    a = ui.value(b)
    ui.change(h)
    z = ui.value(b)
    ui.shot("expanded_2")
    rec("expanded_input_step", chosen=a, after_change=z)


def expanded_tool_step(env, ui, H):
    h, by = H
    ui.go(f"/workflows/run?id={env.workflow(WFOPEN)}")
    ui.p.wait_for_selector(".workflow-expanded-form")
    ui.p.wait_for_timeout(2500)
    ui.shot("tool_step_0")
    c = ui.p.locator(
        ".workflow-expanded-form .ui-portlet-section, .workflow-expanded-form [step-label], .workflow-expanded-form .ui-form-element"
    )
    print("parts", c.count())
    heads = ui.p.locator(".workflow-expanded-form .portlet-header, .workflow-expanded-form .card-header")
    print([x[:40] for x in heads.all_inner_texts()])
    last = heads.last
    last.click()
    ui.p.wait_for_timeout(1500)
    b = ui.p.locator(".workflow-expanded-form .ui-form-element:has(.multiselect)").last
    a = ui.pick_trace(b, "sample_05")
    ui.shot("tool_step_1")
    ui.change(h)
    z = ui.value(b)
    ui.shot("tool_step_2")
    rec("expanded_tool_step", chosen=a, after_change=z)


def simple_collection(env, ui, H):
    h, by = H
    hda = by[1]["id"]
    many_lists(env, h, hda)
    ui.use(h)
    b = openwf(ui, env.workflow(WFC), "samples")
    s = ui.value(b)
    ui.pick(b, "list_05")
    a = ui.value(b)
    ui.shot("collection_1")
    n = ui.runs
    add_list(env, h, hda)
    ui.settle("runs", n)
    z = ui.value(b)
    ui.shot("collection_2")
    rec("simple_collection", start=s, chosen=a, after_change=z)


def tool_form(env, ui, H):
    h, by = H
    ui.go("/?tool_id=cat1")
    b = ui.p.locator('[id="form-element-input1"]')
    b.locator(".multiselect").first.wait_for()
    ui.p.wait_for_timeout(1500)
    ui.pick(b, "sample_05")
    a = ui.value(b)
    ui.change(h, "builds")
    rec("tool_form_dataset", chosen=a, after_change=ui.value(b))


def tool_form_collection(env, ui, H):
    h, by = H
    ui.go("/?tool_id=__FILTER_EMPTY_DATASETS__")
    b = ui.p.locator('[id="form-element-input"]')
    b.locator(".multiselect").first.wait_for()
    ui.p.wait_for_timeout(1500)
    a = ui.pick_trace(b, "list_05")
    ui.change(h, "builds")
    rec("tool_form_collection_24219", chosen=a, after_change=ui.value(b))


def landing(env, ui, H):
    h, by = H
    wf = env.workflow(WF1)
    r = env.post(
        "workflow_landings",
        dict(
            workflow_id=wf,
            workflow_target_type="stored_workflow",
            public=True,
            request_state={"reads": {"values": [{"src": "hda", "id": by[5]["id"]}]}},
        ),
    )
    ui.go(f"/workflow_landings/{r['uuid']}?public=true")
    b = ui.box("reads")
    b.locator(".multiselect").first.wait_for()
    ui.p.wait_for_timeout(2500)
    ui.shot("landing")
    rec("landing", requested=by[5]["name"], form_shows=ui.value(b))


def rerun(env, ui, H):
    h, by = H
    wf = env.workflow(WF1)
    inv = env.post(
        f"workflows/{wf}/invocations",
        dict(history_id=h, inputs={"0": {"src": "hda", "id": by[5]["id"]}}, inputs_by="step_index"),
    )
    inv = inv[0] if isinstance(inv, list) else inv
    env.wait(h)
    ui.go(f"/workflows/rerun?invocation_id={inv['id']}")
    b = ui.box("reads")
    b.locator(".multiselect").first.wait_for()
    ui.p.wait_for_timeout(2500)
    z = ui.value(b)
    badge = ui.p.locator(".form-input-changed-input-badge").count()
    ui.shot("rerun")
    rec("rerun", original=by[5]["name"], form_shows=z, changed_badge=badge)


def convert(env, ui, H):
    for where in ("run", "tool"):
        h = env.history("conv " + where)
        env.upload(h, [("old.fasta", ">a\nACGT\n", "fasta")])
        env.upload(h, [("newest.tabular", "a\t1\n", "tabular")])
        fa = env.contents(h)[0]["id"]
        ui.use(h)
        if where == "run":
            b = openwf(ui, env.workflow(WFT), "table")
            w = "runs"
        else:
            ui.go("/?tool_id=column_param")
            b = ui.p.locator('[id="form-element-input1"]')
            b.locator(".multiselect").first.wait_for()
            ui.p.wait_for_timeout(1500)
            w = "builds"
        s = ui.value(b)
        ui.pick(b, "old.fasta")
        a = ui.value(b)
        n = getattr(ui, w)
        ui.shot(f"convert_{where}_1")
        env.post(
            "tools",
            dict(
                history_id=h, tool_id="column_param", inputs=dict(input1=dict(src="hda", id=fa), col="1", col_names="1")
            ),
        )
        env.wait(h)
        ui.settle(w, n)
        z = ui.value(b)
        ui.shot(f"convert_{where}_2")
        rec(f"convert_{where}", start=s, chosen=a, after_conversion=z)


ALL = [
    simple_search,
    simple_dropped,
    tool_form_deleted,
    simple_scroll,
    simple_onpage,
    simple_multi,
    simple_optional,
    expanded,
    expanded_tool_step,
    tool_form,
    landing,
    rerun,
    simple_deleted,
    simple_failed,
    simple_hidden,
    simple_pushed_off,
    simple_collection,
    tool_form_collection,
    convert,
]
only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
with sync_playwright() as pw:
    env = Env()
    ui = UI(pw, env)
    h = env.history("60 samples")
    by = env.many(h)
    ui.use(h)
    for f in ALL:
        if only and f.__name__ not in only:
            continue
        ui.use(h)
        try:
            f(env, ui, (h, by))
        except Exception as e:
            print("FAILED", f.__name__, str(e)[:700])
            ui.shot("fail_" + f.__name__)
