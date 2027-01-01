"""Does the workflow editor's Options panel survive changes? One page load: stock, then with "settings"
registered as a known panel through the store's own setSpecialPanelActivityIds."""
import sys, time
from playwright.sync_api import sync_playwright
BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
STATE = """() => Object.entries(localStorage).filter(([k])=>k.includes('current-side-bar-workflow-editor')).map(([k,v])=>v)
  .concat(document.querySelector('.activity-settings-item') ? 'Options shown' : 'Options gone')"""
REGISTER = """async (url) => {
  const s = (await import(url)).useActivityStore('workflow-editor'); s.setSpecialPanelActivityIds(['workflow-best-practices','settings']); return url }"""
t0 = time.time()
def log(*a): print(f"{time.time()-t0:5.1f}s", *a, flush=True)
with sync_playwright() as p:
    br = p.chromium.launch(); ctx = br.new_context(viewport={"width": 1400, "height": 900}); page = ctx.new_page()
    page.set_default_timeout(45000); store_url = []
    page.on("request", lambda q: store_url.append(q.url) if "/stores/activityStore.ts" in q.url else None)
    page.on("pageerror", lambda e: log("pageerror", str(e)[:200]))
    u = f"probe{int(time.time()*1000)}"
    ctx.request.get(BASE + "/login/start"); ctx.request.get(BASE + "/history/current_history_json"); page.goto(BASE + "/context", wait_until="commit")
    token = page.evaluate("async () => (await (await fetch(\"/context\")).json()).session_csrf_token")
    log("register", page.evaluate("""async ([u,t]) => { const r = await fetch("/user/create",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email:u+"@example.org",username:u,password:"123456",confirm:"123456",session_csrf_token:t})}); return [r.status, r.ok ? "" : await r.text()]}""", [u, token]))
    wid = ctx.request.post(BASE + "/api/workflows", data={"workflow": {"a_galaxy_workflow": "true", "format-version": "0.1", "name": "probe", "annotation": "", "tags": [], "steps": {}}}).json()["id"]
    page.goto(f"{BASE}/workflows/edit?id={wid}", wait_until="commit")
    page.wait_for_selector("#workflow-name"); log("editor loaded"); page.wait_for_timeout(1000)
    def options():
        if "Options gone" in page.evaluate(STATE): page.click("#activity-settings")
        page.wait_for_selector(".activity-settings-item"); page.wait_for_timeout(500)
    log("store modules", store_url)
    n = 0
    def comment():
        global n
        page.click("[data-tool='text_comment']")
        page.mouse.move(620, 130 + 110*n); page.mouse.down(); page.mouse.move(800, 220 + 110*n, steps=6); page.mouse.up(); n += 1
    def undo(): page.keyboard.press("Escape"); page.locator("#workflow-canvas").click(position={"x": 700, "y": 700}); page.keyboard.press("Control+z")
    def save(): page.click("#activity-save-workflow"); page.wait_for_timeout(1500)
    for mode in ("stock", "settings registered"):
        if mode != "stock": log("store", page.evaluate(REGISTER, store_url[0]))
        for name, act in (("add comment", comment), ("save", save), ("add comment", comment), ("undo", undo)):
            options(); before = page.evaluate(STATE); act(); page.wait_for_timeout(700)
            badge = page.locator("#activity-workflow-undo-redo").inner_text().split()
            log(f"{mode} | {name}: {before} -> {page.evaluate(STATE)} changes={badge}")
        page.screenshot(path=f"{OUT}/{mode.split()[0]}.png")
    br.close()
