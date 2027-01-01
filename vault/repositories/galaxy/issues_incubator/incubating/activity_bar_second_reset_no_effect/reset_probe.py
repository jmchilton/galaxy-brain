"""Hide, reset, hide, reset in the Activity Bar, logged in as a new throwaway user.

usage: reset_probe.py BASE_URL OUT_DIR MODE    MODE: stock | reload | patched | editor | editor_patched
"""
import sys, time
from playwright.sync_api import sync_playwright
BASE, OUT, MODE = sys.argv[1:4]
OLD, NEW = "currentDefaultActivities.value.slice()", "currentDefaultActivities.value.map((a) => ({ ...a }))"
EDITOR = MODE.startswith("editor")
ITEM = "workflow-download" if EDITOR else "libraries"
patched = []
def patch(route):
    r = route.fetch(); b = r.text()
    if OLD in b:
        patched.append(1); b = b.replace(OLD, NEW)
    route.fulfill(response=r, body=b)
with sync_playwright() as p:
    br = p.chromium.launch(); page = br.new_page(viewport={"width": 1400, "height": 900}); page.set_default_timeout(15000)
    if "patched" in MODE:
        page.route("**/activityStore.ts*", patch)
    def say(what): print(f"{MODE:15} {what:16} {ITEM} on bar: {page.locator(f'#activity-{ITEM}').count() == 1}", flush=True)
    def load(path):
        page.goto(BASE + path, wait_until="domcontentloaded"); page.wait_for_selector("#activity-settings"); page.wait_for_timeout(1000)
    def more():
        if not page.locator(".activity-settings-item").count():
            page.locator("#activity-settings").click()
        page.wait_for_selector(".activity-settings-item")
    def hide():
        more(); page.locator(f"[data-activity-id='{ITEM}'] [data-description='hide activity']").click(); page.wait_for_timeout(400)
    def reset():
        more(); page.locator("[data-description='restore factory settings']").click()
        page.get_by_role("button", name="OK", exact=True).click(); page.wait_for_timeout(600)
    try:
        page.goto(BASE, wait_until="domcontentloaded"); page.wait_for_selector("#activity-tools"); page.wait_for_timeout(4000)  # let anonymous requests finish, or they replace the login cookie
        name = f"probe{MODE.replace('_', '')}{int(time.time())}"
        status = page.evaluate("""async (n) => {
            const t = (await (await fetch('/context')).json()).session_csrf_token;
            const r = await fetch('/user/create', {method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username: n, email: n + '@example.org', password: 'probe-123456', confirm: 'probe-123456', session_csrf_token: t})});
            return r.status }""", name)
        print(MODE, "register", status)
        load("/workflows/edit" if EDITOR else "/")
        say("start")
        for n in (1, 2):
            hide(); say(f"hide {n}")
            if n == 2 and MODE == "reload":
                load("/"); say("page reload")
            reset(); say(f"reset {n}"); page.screenshot(path=f"{OUT}/{MODE}_reset{n}.png")
        if MODE == "stock":
            load("/"); say("page reload"); reset(); say("reset 3")
    except Exception as e:
        print(MODE, "FAILED", str(e)[:400]); page.screenshot(path=f"{OUT}/{MODE}_failed.png")
    print(MODE, "patched files", len(patched)); br.close()
