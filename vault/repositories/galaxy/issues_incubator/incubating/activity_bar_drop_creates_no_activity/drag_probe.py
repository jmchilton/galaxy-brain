"""Real-mouse drag of a history dataset onto the Activity Bar, stock and with the id lookup patched in the browser."""
import json, sys, time
from playwright.sync_api import sync_playwright
BASE, OUT = sys.argv[1], sys.argv[2]
OLD = "const targetId = target.id;"
NEW = "const targetId = target.querySelector(\"[id^='activity-']\")?.id;"
patched = []
def patch(route):
    r = route.fetch(); b = r.text()
    if OLD in b:
        patched.append(route.request.url); b = b.replace(OLD, NEW)
    route.fulfill(response=r, body=b)
BAR = "() => [...document.querySelectorAll('[data-description=\"activity bar\"] [id^=activity-]')].map(e=>e.id)"
with sync_playwright() as p:
    br = p.chromium.launch()
    for mode in ("stock", "patched"):
        ctx = br.new_context(viewport={"width": 1400, "height": 900}); page = ctx.new_page()
        if mode == "patched":
            page.route("**/ActivityBar.vue*", patch)
        page.goto(BASE, wait_until="domcontentloaded", timeout=20000)
        page.wait_for_selector("#activity-workflows", timeout=20000)
        res = page.evaluate("""async () => {
          const h = await (await fetch('/history/current_history_json')).json();
          const r = await fetch('/api/tools/fetch',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({history_id:h.id,targets:[{destination:{type:'hdas'},elements:[{src:'pasted',paste_content:'a\\tb\\n',name:'drag me',ext:'tabular'}]}]})});
          return [h.id, r.status]}""")
        print(mode, "upload", res)
        item = page.locator(".content-item", has_text="drag me").first
        item.wait_for(timeout=20000)
        page.wait_for_selector(".content-item[data-state=ok]", timeout=20000)
        page.evaluate("""() => {window.ev=[]; for (const t of ['dragstart','dragenter','dragover','dragleave','drop','dragend'])
          document.addEventListener(t,e=>{const i=e.target.closest?.('.activity-item'); const s=t+(i?` item.id="${i.id}" link.id="${i.querySelector('a')?.id}"`:''); if(window.ev.at(-1)!==s) window.ev.push(s)},true)}""")
        before = page.evaluate(BAR)
        def center(sel):
            b = (page.locator(sel).first if isinstance(sel, str) else sel).bounding_box(); return b["x"]+b["width"]/2, b["y"]+b["height"]/2
        for label, stops in (("onto one", ["#activity-workflows"]), ("across several", ["#activity-tools", "#activity-workflows", "#activity-visualizations"])):
            x, y = center(item.locator(".content-title, .name").first if item.locator(".content-title, .name").count() else item)
            page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x-15, y+3, steps=4)
            for s in stops:
                if page.locator(s).count():
                    page.mouse.move(*center(s), steps=15); page.wait_for_timeout(250)
                    print(mode, label, "hover", s, [i for i in page.evaluate(BAR) if "dataset" in i])
            if label == "onto one": page.screenshot(path=f"{OUT}/{mode}_hover.png")
            page.mouse.up(); page.wait_for_timeout(700)
            after = page.evaluate(BAR)
            print(mode, label, "dropped; added:", [i for i in after if i not in before])
            print("  events", json.dumps(page.evaluate("()=>window.ev.splice(0)")[:14]))
            page.screenshot(path=f"{OUT}/{mode}_{label.replace(' ','_')}.png")
        page.reload(wait_until="domcontentloaded"); page.wait_for_selector("#activity-workflows", timeout=20000); page.wait_for_timeout(1000)
        print(mode, "after reload", [i for i in page.evaluate(BAR) if "dataset" in i], "patched files", len(patched))
        ctx.close()
    br.close()
