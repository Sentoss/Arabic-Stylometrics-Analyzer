"""Drive the page in Chrome against the local stand-in: annotate, save unfinished,
finish, review; phone and desktop screenshots."""
import json, sys, urllib.request
from playwright.sync_api import sync_playwright
BASE = "http://localhost:8787/"
A, R = "CHANGE-ME-annotator", "CHANGE-ME-reviewer"
fails = 0
def ok(c, m):
    global fails
    print(("ok   " if c else "FAIL ") + m); fails += (not c)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    errs = []
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE + "?k=" + A); pg.wait_for_selector(".word")
    n = pg.locator(".word").count()
    ok(n > 5, f"sentence loaded with {n} word cards")
    ok(pg.locator("#done").is_disabled(), "تمت is disabled before every word is checked")
    ok("باقٍ" in pg.inner_text(".count"), "remaining-words counter shown")
    # sentence on the left, words on the right (desktop)
    side = pg.locator(".side").bounding_box(); words = pg.locator(".words").bounding_box()
    ok(side["x"] < words["x"], "desktop: sentence on the left, words on the right")
    pg.click("#ctxb"); ok(pg.locator(".ctx").count() == 1, "context button shows the paragraph")
    pg.screenshot(path="test/desktop.png", full_page=False)
    # change a field on word 2 -> it counts as checked; press ✓ on word 1
    pg.locator('select[data-i="1"][data-k="f"]').select_option("خبر")
    pg.locator('[data-ok="0"]').click()
    ok(pg.locator(".word.ok").count() == 2, "changing a field or pressing ✓ marks the word as checked")
    sid = pg.evaluate("window.__page.S.id")
    pg.click("#partial"); pg.wait_for_timeout(600)
    d = json.loads(urllib.request.urlopen(BASE + "dump").read())
    st = [r for r in d["status"] if r[0] == sid][0]
    ok(st[2] == "ناقصة" and st[3] == 2, f"saved unfinished: state {st[2]}, {st[3]} words checked")
    w2 = [r for r in d["words"] if r[0] == sid and r[1] == 2][0]
    ok(w2[3] == "خبر", "the changed function is in the sheet")
    # a second annotator (new browser) gets the partial sentence first, with its answers
    ctx2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    p2 = ctx2.new_page(); p2.on("pageerror", lambda e: errs.append(str(e)))
    p2.goto(BASE + "?k=" + A); p2.wait_for_selector(".word")
    ok(p2.evaluate("window.__page.S.id") == sid, "the next annotator continues the partly done sentence")
    ok(p2.locator(".word.ok").count() == 2, "with the two checked words kept")
    sb = p2.locator(".side").bounding_box()
    ok(sb["y"] < p2.locator(".words").bounding_box()["y"], "phone: sentence pinned above the words")
    p2.screenshot(path="test/phone.png", full_page=False)
    for i in range(p2.locator(".okb").count()):
        btn = p2.locator(f'[data-ok="{i}"]')
        if "on" not in (btn.get_attribute("class") or ""):
            btn.click()
    ok(not p2.locator("#done").is_disabled(), "تمت enabled once every word is checked")
    p2.click("#done"); p2.wait_for_timeout(600)
    d = json.loads(urllib.request.urlopen(BASE + "dump").read())
    ok([r for r in d["status"] if r[0] == sid][0][2] == "مكتملة", "finished -> مكتملة")
    # reviewer
    p3 = b.new_page(); p3.goto(BASE + "?k=" + R); p3.wait_for_selector(".word")
    ok(p3.evaluate("window.__page.S.id") == sid and "مراجِع" in p3.inner_text("#role"), "the reviewer gets it")
    p3.click("#approve"); p3.wait_for_timeout(600)
    d = json.loads(urllib.request.urlopen(BASE + "dump").read())
    ok([r for r in d["status"] if r[0] == sid][0][2] == "مراجَعة", "approved -> مراجَعة")
    # drafts survive a reload
    pg.goto(BASE + "?k=" + A); pg.wait_for_selector(".word"); sid2 = pg.evaluate("window.__page.S.id")
    pg.locator('[data-ok="0"]').click(); pg.reload(); pg.wait_for_selector(".word")
    ok(pg.evaluate("window.__page.S.id") == sid2 and pg.locator(".word.ok").count() >= 1, "a draft survives a reload")
    # broken sentence: the annotator marks it, the reviewer removes it
    sid2 = pg.evaluate("window.__page.S.id")
    pg.check("#skip"); pg.click("#done"); pg.wait_for_timeout(800)
    p4 = b.new_page(); p4.goto(BASE + "?k=" + R); p4.wait_for_selector(".word")
    ok(p4.evaluate("window.__page.S.id") == sid2 and p4.locator(".flag").count() == 1
       and p4.locator("#remove").count() == 1 and p4.locator("#approve").count() == 0,
       "the reviewer sees the broken-sentence flag with remove / send back")
    p4.click("#remove"); p4.wait_for_timeout(800)
    d = json.loads(urllib.request.urlopen(BASE + "dump").read())
    ok([r for r in d["status"] if r[0] == sid2][0][2] == "محذوفة", "removed -> محذوفة")
    ok("محذوفة 1" in p4.inner_text("#stats"), "the counts show the removed sentence")
    pg2 = b.new_page(); pg2.goto(BASE + "?k=wrong"); pg2.wait_for_timeout(800)
    ok("الرابط غير صحيح" in pg2.inner_text("body"), "a wrong link is refused")
    ok(not errs, "no script errors" + (": " + "; ".join(errs[:3]) if errs else ""))
    b.close()
print(f"{fails} FAILED" if fails else "all passed")
