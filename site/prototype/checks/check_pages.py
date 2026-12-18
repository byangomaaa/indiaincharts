"""Page checks, per page. Usage: check_pages.py <base_url> <out_dir> <page> [<page> ...]"""
import sys, os, json, re, html as htmllib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "options"))
from textstd import banned_phrases
OPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "options")
from playwright.sync_api import sync_playwright
from PIL import Image
base, out, pages = sys.argv[1].rstrip("/"), sys.argv[2], sys.argv[3:]
res = {}
def is_favicon(m):  # only the browser's own favicon request is ignored; any other failed request is an error
    return "favicon" in (m.location.get("url") or "").lower()
PHONE = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
with sync_playwright() as p:
  b = p.chromium.launch(channel="chrome")
  for page_file in pages:
    url = base + "/" + page_file; pdir = f"{out}/{page_file.replace('.html', '')}"; os.makedirs(f"{pdir}/img", exist_ok=True)
    for name, kw in [("phone", PHONE), ("desk", dict(viewport={"width": 1280, "height": 800}))]:
        for th in ("light", "dark"):
            ctx = b.new_context(accept_downloads=True, **kw); pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and not is_favicon(m) else None)
            pg.goto(f"{url}#theme={th}"); pg.wait_for_timeout(900)
            vw, vh = kw["viewport"]["width"], kw["viewport"]["height"]
            FIGS = pg.evaluate("[...new Set([...document.querySelectorAll('.sfoot')].map(s => s.dataset.fig))]")
            r = {"figs": FIGS, "overflow": pg.evaluate("document.documentElement.scrollWidth > innerWidth"),
                 "font": pg.evaluate("document.fonts.check('700 20px \"Anek Latin\"') && [...document.fonts].some(f => f.status === 'loaded')"),
                 "first_sight_ads": pg.evaluate("""() => [...document.querySelectorAll('.ad')].map(a => { const b = a.getBoundingClientRect();
                     const vis = Math.max(0, Math.min(b.bottom, innerHeight) - Math.max(b.top, 0)); return [a.className, b.height ? Math.round(100 * vis / b.height) : 0]; }).filter(x => x[1] > 0)"""),
                 "page_height": pg.evaluate("document.documentElement.scrollHeight")}
            if th == "light":
                r["strips"] = pg.evaluate("""() => [...document.querySelectorAll('.sfoot')].map(s => { const b = s.getBoundingClientRect(); return [s.dataset.fig, s.querySelectorAll('.si').length, Math.round(b.left) >= 0 && Math.round(b.right) <= innerWidth, s.dataset.link.replace('https://indiaincharts.com', '')]; })""")
                r["targets_min"] = pg.evaluate("Math.min(...[...document.querySelectorAll('.si,.tl')].filter(e => e.offsetParent).map(e => Math.min(e.getBoundingClientRect().width, e.getBoundingClientRect().height)))")
                sel = ".chartbox.m .hit" if name == "phone" else ".chartbox.d .hit"
                if pg.locator(sel).count() > 5:
                    hit = pg.locator(sel).nth(5); hit.scroll_into_view_if_needed()
                    hit.tap() if name == "phone" else hit.hover()
                    r["tooltip"] = pg.locator(".chartbox:visible .tip").first.inner_text().replace("\n", " | ")
                    pg.locator("h1").click(); r["tooltip_closes"] = pg.locator(".chartbox:visible .tip").first.is_hidden()
                # map tap shows a value
                if pg.locator(".indiamap .st:not(.nodata):not(.dispute)").count() > 3:
                    st = pg.locator(".indiamap .st:not(.nodata):not(.dispute)").nth(3); st.scroll_into_view_if_needed()
                    st.tap() if name == "phone" else st.click()
                    r["map_tap"] = pg.locator(".maptip").inner_text()
                pg.evaluate("document.querySelector('#table thead th:nth-child(2)').scrollIntoView({block: 'center'})"); pg.locator("#table thead th").nth(1).click(); pg.wait_for_timeout(100)
                r["sort_first"] = pg.locator("#data-table tbody tr").first.inner_text().split("\t")[0]
                # menu vs anchor ad: put the table strip at ~60% of the screen and open the menu
                pg.evaluate("""() => { const s = document.querySelector('.sfoot[data-fig=table]'); scrollTo(0, scrollY + s.getBoundingClientRect().top - innerHeight * 0.6); }""")
                pg.locator('.sfoot[data-fig=table] .si[data-net=dl]').click(); pg.wait_for_timeout(150)
                r["menu_clear"] = pg.evaluate("""() => { const m = document.getElementById('m-table'); return [...m.querySelectorAll('button,a')].every(x => { const b = x.getBoundingClientRect();
                    const e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return b.top >= 0 && b.bottom <= innerHeight && e && m.contains(e); }); }""")
                r["menu_items"] = pg.locator("#m-table button, #m-table a").count()
                pg.screenshot(path=f"{pdir}/{name}-menu.png")
                pg.keyboard.press("Escape"); pg.wait_for_timeout(50)
                r["escape_focus"] = pg.evaluate("document.activeElement.dataset.net || document.activeElement.tagName")
                imgs = {}
                for f in FIGS:
                    for sz in (["1080x1350", "1200x675", "1080x1920"] if name == "desk" else ["1080x1350"]):
                        dlb = pg.locator(f'.sfoot[data-fig="{f}"] .si[data-net="dl"]'); dlb.scroll_into_view_if_needed(); dlb.click()
                        with pg.expect_download(timeout=20000) as di:
                            pg.locator(f'#m-{f} button[data-size="{sz}"]').click()
                        path = f"{pdir}/img/{name}-{f}-{sz}.png"; di.value.save_as(path)
                        imgs[f"{f}-{sz}"] = Image.open(path).size == tuple(map(int, sz.split("x")))
                r["images_ok"] = f"{sum(imgs.values())}/{len(imgs)}"
                if name == "desk":
                    f0 = FIGS[0]; f1 = FIGS[-2] if len(FIGS) > 1 else FIGS[0]
                    pg.locator(f'#{f0} .si[data-net=ig]').click(); pg.wait_for_timeout(100)
                    r["ig_desktop_menu"] = pg.locator(f"#m-{f0}").inner_text().split("\n")[0][:60]
                    pg.keyboard.press("Escape")
                    with pg.expect_popup() as pi:
                        pg.locator(f'#{f1} .si[data-net="li"]').click()
                    r["linkedin_share"] = pi.value.url[:110]; pi.value.close()
                    pg.locator(f'#{f1} .si[data-net="x"]').hover(); pg.wait_for_timeout(150)
                    pg.screenshot(path=f"{pdir}/desk-hover.png", clip={"x": 0, "y": max(0, pg.locator(f'#{f1} .sfoot').bounding_box()["y"] - 80), "width": 1280, "height": 220})
            r["errors"] = [x for x in errs if "favicon" not in x.lower()]
            r["table_caption_visible"] = pg.evaluate("""() => { const c = document.querySelector('#data-table caption'); if (!c) return null; c.scrollIntoView();
                const b = c.getBoundingClientRect(); const wrap = c.closest('.tablewrap, .tablescroll'); const w = wrap ? wrap.getBoundingClientRect() : {left: 0, right: innerWidth};
                return {left: Math.round(b.left), right: Math.round(b.right), vw: innerWidth, ok: b.left >= w.left - 1 && b.right <= Math.min(w.right, innerWidth) + 1}; }""")
            ctx.close()
            ctx = b.new_context(**kw); pg = ctx.new_page(); pg.goto(f"{url}#theme={th}"); pg.wait_for_timeout(700)
            pg.screenshot(path=f"{pdir}/{name}-{th}-first.png"); pg.screenshot(path=f"{pdir}/{name}-{th}.png", full_page=True)
            res[f"{page_file}:{name}-{th}"] = r; ctx.close()
    # red state visible at first sight on phones, without the prototype banner (production)
    for vw_, vh_ in (((390, 844), (360, 740)) if page_file == "a-atlas.html" else ()):
        ctx = b.new_context(viewport={"width": vw_, "height": vh_}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = ctx.new_page()
        pg.goto(url); pg.add_style_tag(content=".proto{display:none}"); pg.wait_for_timeout(600)
        res[f"{page_file}:red_state_{vw_}x{vh_}"] = pg.evaluate("""() => { const s = document.querySelector('.indiamap .mine .shape').getBoundingClientRect(), a = document.querySelector('.ad.anchor').getBoundingClientRect();
            return {state_bottom: Math.round(s.bottom), anchor_top: Math.round(a.top), fully_visible: s.bottom <= a.top}; }""")
        pg.screenshot(path=f"{pdir}/prod-{vw_}.png"); ctx.close()

    # ---- R25: space between a share strip and the next in-content ad, open menus vs ads, strip vs the phone anchor ad ----
    for vw_, vh_, tag in ((390, 844, "phone"), (1280, 800, "desk")):
        kw_ = PHONE if tag == "phone" else dict(viewport={"width": 1280, "height": 800})
        ctx = b.new_context(**kw_); pg = ctx.new_page(); pg.goto(url + "#theme=light"); pg.wait_for_timeout(700)
        r25 = {}
        r25["gaps"] = pg.evaluate("""() => { const strips = [...document.querySelectorAll('.sfoot')], out = [];
            for (const ad of document.querySelectorAll('.ad.in')) { const prev = strips.filter(s => s.compareDocumentPosition(ad) & Node.DOCUMENT_POSITION_FOLLOWING).pop();
              if (!prev) continue; const sb = prev.getBoundingClientRect().bottom, lb = ad.querySelector('.adl').getBoundingClientRect().top;
              out.push([prev.dataset.fig, Math.round((lb - sb) * 10) / 10]); } return out; }""")
        r25["menu_over_ad"] = []
        for f in pg.evaluate("[...document.querySelectorAll('.sfoot')].map(s => s.dataset.fig)"):
            pg.evaluate(f"document.querySelector('.sfoot[data-fig=\"{f}\"]').scrollIntoView({{block: 'center'}})")
            pg.locator(f'.sfoot[data-fig="{f}"] .si[data-net=dl]').click(); pg.wait_for_timeout(120)
            r25["menu_over_ad"].append([f, pg.evaluate("""(f) => { const m = document.getElementById('m-' + f).getBoundingClientRect(); return [...document.querySelectorAll('.ad.in')].some(a => { const q = a.getBoundingClientRect(); return q.top < m.bottom && q.bottom > m.top; }); }""", f)])
            pg.keyboard.press("Escape"); pg.wait_for_timeout(40)
        if tag == "phone":  # scroll each strip as far from the fixed anchor ad as the page allows; report the clear space above it
            r25["anchor_clear"] = pg.evaluate("""() => { const a = document.querySelector('.ad.anchor').getBoundingClientRect().top, out = [];
                for (const s of document.querySelectorAll('.sfoot')) { scrollTo(0, scrollY + s.getBoundingClientRect().bottom - (a - 48)); out.push([s.dataset.fig, Math.round(a - s.getBoundingClientRect().bottom)]); } return out; }""")
        res[f"{page_file}:r25_{tag}"] = r25; ctx.close()

    # ---- page-level checks (all pages) ----
    raw = open(os.path.join(OPT, page_file), encoding="utf-8").read()
    res[f"{page_file}:static"] = {"html_kb": round(len(raw.encode()) / 1024, 1), "under_100kb": len(raw.encode()) < 100 * 1024, "banned_phrases": banned_phrases(raw)}
    # ---- table scroll width at phone and desktop sizes (ranking and calculator tables must not scroll sideways) ----
    ts = {}
    for vw_ in (360, 390, 1280):
        ctx = b.new_context(viewport={"width": vw_, "height": 800}, is_mobile=vw_ < 700, has_touch=vw_ < 700); pg = ctx.new_page(); pg.goto(url + "#theme=light"); pg.wait_for_timeout(500)
        ts[str(vw_)] = pg.evaluate("""() => [...document.querySelectorAll('.tablescroll, .tablewrap')].map(e => [e.className, e.scrollWidth, e.clientWidth])""")
        ctx.close()
    res[f"{page_file}:tablescroll"] = ts
    # ---- ranking pages ----
    if page_file in ("richest-state.html", "poorest-state.html"):
        ctx = b.new_context(accept_downloads=True, viewport={"width": 1280, "height": 800}); pg = ctx.new_page(); rerrs = []
        pg.on("pageerror", lambda e: rerrs.append(str(e))); pg.on("console", lambda m: rerrs.append(m.text) if m.type == "error" and not is_favicon(m) else None)
        pg.goto(url + "#theme=light"); pg.wait_for_timeout(700)
        rr = {}
        rr["radios"] = pg.evaluate("[...document.querySelectorAll('input[name=m]')].map(r => r.id + (r.checked ? '*' : ''))")
        rr["hbars_visible_before"] = pg.evaluate("[...document.querySelectorAll('.hbars')].filter(h => h.offsetParent).map(h => h.dataset.m)")
        keys = pg.evaluate("[...document.querySelectorAll('input[name=m]')].map(r => r.id.slice(2))"); rr["switch_keys"] = {}
        for k in keys:
            pg.evaluate("scrollTo(0, 0)"); pg.locator(f"label[for=m-{k}]").click(); pg.wait_for_timeout(200)
            rr["switch_keys"][k] = pg.evaluate("""(k) => { const hl = (() => { const t = document.createElement('i'); t.style.color = getComputedStyle(document.documentElement).getPropertyValue('--hl'); document.body.append(t); const c = getComputedStyle(t).color; t.remove(); return c; })();
                const el = document.querySelector('path.lead-' + k) || document.querySelector('.lead-' + k + ' path') || document.querySelector('.lead-' + k);
                const mk = document.querySelector('.mk.ld-' + k + ' circle');
                return {hbars_visible: [...document.querySelectorAll('.hbars')].filter(h => h.offsetParent).map(h => h.dataset.m),
                        lead_fill: el ? [getComputedStyle(el).fill, hl, getComputedStyle(el).fill === hl] : 'no .lead-' + k,
                        marker_fill: mk ? [getComputedStyle(mk).fill, hl, getComputedStyle(mk).fill === hl] : 'no .mk.ld-' + k + ' circle'}; }""", k)
        rr["hbars_visible_after"] = rr["switch_keys"][keys[-1]]["hbars_visible"]
        # no leader in these data is a small unit, so mark one marker as leader and check the rule paints it
        rr["marker_rule_synthetic"] = pg.evaluate("""(k) => { const m = document.querySelector('.mk'); if (!m) return 'no .mk'; m.classList.add('ld-' + k);
            const t = document.createElement('i'); t.style.color = getComputedStyle(document.documentElement).getPropertyValue('--hl'); document.body.append(t); const hl = getComputedStyle(t).color; t.remove();
            const c = m.querySelector('circle:not(.hit)'); const f = getComputedStyle(c).fill; m.classList.remove('ld-' + k); return [f, hl, f === hl]; }""", keys[-1])
        for f in ("map", "rank"):
            dlb = pg.locator(f'.sfoot[data-fig="{f}"] .si[data-net="dl"]'); dlb.scroll_into_view_if_needed(); dlb.click()
            with pg.expect_download(timeout=20000) as di: pg.locator(f'#m-{f} button[data-size="1080x1350"]').click()
            path = f"{pdir}/img/after-switch-{f}.png"; di.value.save_as(path); rr[f"after_switch_{f}_size"] = Image.open(path).size
            sb_ = pg.locator(f'.sfoot[data-fig="{f}"]'); kk = keys[-1]
            rr[f"title_{kk}_{f}"] = sb_.get_attribute(f"data-title-{kk}")
            rr[f"data_source_{f}"] = sb_.get_attribute(f"data-source-{kk}") or sb_.get_attribute("data-source")
        # carried-over: draw path uses data-source and skips hidden .hbars (captured through canvas text/DOM hooks)
        pg.evaluate("""() => { window.__L = []; const o = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (t) { window.__L.push(String(t)); return o.apply(this, arguments); }; }""")
        pg.evaluate("scrollTo(0, 0)"); pg.locator("label[for=m-%s]" % keys[-1]).click()
        pg.evaluate("window.__L.length = 0"); dlb = pg.locator('.sfoot[data-fig="rank"] .si[data-net="dl"]'); dlb.scroll_into_view_if_needed(); dlb.click()
        with pg.expect_download(timeout=20000): pg.locator('#m-rank button[data-size="1200x675"]').click()  # not drawn before, so not cached
        rr["draw_text"] = pg.evaluate("window.__L")
        txt = " ".join(rr["draw_text"]); src = rr["data_source_rank"] or ""
        frag = htmllib.unescape(src)[:25]
        rr["credit_is_data_source"] = bool(src) and txt.count(htmllib.unescape(src).split(",")[0]) >= 1 and "Source: MoSPI, state GSDP" not in txt and any(t.startswith(htmllib.unescape(src)[:30]) for t in rr["draw_text"])
        rr["hidden_measure_not_drawn"] = {"visible_hbars": rr["hbars_visible_after"], "drawn_has_gdp_words": any("GSDP" in t for t in rr["draw_text"])}
        rr["drawn_source_line"] = [t for t in rr["draw_text"] if t.startswith("Source")]; rr["draw_text"] = rr["draw_text"][:6]
        # keyboard: tab to the switch, arrow keys change it
        pg.evaluate("scrollTo(0, 0); document.activeElement.blur()"); pg.reload(); pg.wait_for_timeout(500); pg.keyboard.press("Tab")
        foc = pg.evaluate("document.activeElement.name + ':' + document.activeElement.id")
        n = 0
        while not foc.startswith("m:") and n < 40: pg.keyboard.press("Tab"); foc = pg.evaluate("document.activeElement.name + ':' + document.activeElement.id"); n += 1
        before = pg.evaluate("document.querySelector('input[name=m]:checked').id"); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(100)
        rr["keyboard"] = {"focused": foc, "before": before, "after": pg.evaluate("document.querySelector('input[name=m]:checked').id")}
        rr["errors"] = [x for x in rerrs if "favicon" not in x.lower()]
        res[f"{page_file}:ranking"] = rr; ctx.close()
        # dark map recolour with the switch
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); pg = ctx.new_page(); pg.goto(url + "#theme=dark"); pg.wait_for_timeout(500)
        pg.locator("label[for=m-p]").click(); pg.wait_for_timeout(200); pg.locator("#map").scroll_into_view_if_needed(); pg.screenshot(path=f"{pdir}/phone-dark-switched.png"); ctx.close()
    # ---- calculator ----
    if page_file == "inflation-calculator.html":
        ctx = b.new_context(viewport={"width": 1280, "height": 800}); pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and not is_favicon(m) else None)
        pg.goto(url + "#theme=light"); pg.wait_for_timeout(600)
        cc = {}
        pg.fill("#c-amount", "1,00,000"); pg.wait_for_timeout(100)
        cc["result"] = pg.inner_text("#c-result"); cc["has_rupee_no_nan"] = "₹" in cc["result"] and "NaN" not in cc["result"]
        opts = pg.evaluate("[...document.querySelectorAll('#c-from option')].map(o => o.value)")
        opts_to = pg.evaluate("[...document.querySelectorAll('#c-to option')].map(o => o.value)")
        cc["from_options"] = [opts[0], opts[-1], len(opts)]; cc["same_options"] = opts == opts_to
        cc["defaults"] = [pg.input_value("#c-from"), pg.input_value("#c-to")]
        pg.fill("#c-amount", "100"); pg.wait_for_timeout(50)
        cc["fwd_sentence"] = pg.inner_text(".cres"); cc["fwd_rate"] = pg.inner_text("#c-rate")
        # same date: error
        pg.select_option("#c-from", opts[-1]); pg.select_option("#c-to", opts[-1]); pg.wait_for_timeout(100)
        cc["err_text"] = pg.inner_text(".cerr"); cc["err_visible"] = pg.locator(".cerr").is_visible()
        cc["card_error_state_h"] = pg.evaluate("Math.round(document.getElementById('calc').getBoundingClientRect().height)")
        # reverse: latest month back to the first year
        pg.select_option("#c-from", opts[-1]); pg.select_option("#c-to", opts[0]); pg.wait_for_timeout(100)
        cc["rev_sentence"] = pg.inner_text(".cres"); cc["rev_rate"] = pg.inner_text("#c-rate"); cc["rev_err_visible"] = pg.locator(".cerr").is_visible()
        cc["rev_value"] = float(pg.inner_text("#c-result").replace("₹", "").replace(",", ""))
        cc["card_rev_state_h"] = pg.evaluate("Math.round(document.getElementById('calc').getBoundingClientRect().height)")
        cc["url_after_reverse"] = pg.evaluate("location.search")
        # swap puts them back and the forward value is above 100
        bb = pg.locator("#c-swap").bounding_box(); cc["swap_size"] = [round(bb["width"]), round(bb["height"])]; cc["swap_label"] = pg.get_attribute("#c-swap", "aria-label")
        pg.click("#c-swap"); pg.wait_for_timeout(100)
        cc["after_swap"] = [pg.input_value("#c-from"), pg.input_value("#c-to")]; cc["swap_value"] = float(pg.inner_text("#c-result").replace("₹", "").replace(",", ""))
        pg.select_option("#c-from", opts[0]); pg.select_option("#c-to", opts[-1]); pg.wait_for_timeout(100)
        cc["card_ok_state_h"] = pg.evaluate("Math.round(document.getElementById('calc').getBoundingClientRect().height)")
        pg.fill("#c-amount", ""); pg.dispatch_event("#c-amount", "input"); pg.wait_for_timeout(100)
        cc["card_empty_state_h"] = pg.evaluate("Math.round(document.getElementById('calc').getBoundingClientRect().height)")
        cc["empty_err"] = pg.inner_text(".cerr")
        cc["card_height_stable"] = len({cc["card_error_state_h"], cc["card_ok_state_h"], cc["card_empty_state_h"], cc["card_rev_state_h"]}) == 1
        ctx.close()
        ctx = b.new_context(viewport={"width": 1280, "height": 800}); pg = ctx.new_page(); pg.goto(url + "?amount=500&from=2015"); pg.wait_for_timeout(600)
        cc["query_amount"] = pg.input_value("#c-amount"); cc["query_from"] = pg.input_value("#c-from"); cc["query_result"] = pg.inner_text("#c-result"); ctx.close()
        ctx = b.new_context(viewport={"width": 1280, "height": 800}); pg = ctx.new_page(); pg.goto(url + "?amount=100&from=2025-12&to=2013"); pg.wait_for_timeout(600)
        cc["query_rev"] = [pg.input_value("#c-from"), pg.input_value("#c-to"), pg.inner_text(".cres"), pg.inner_text("#c-rate")]; ctx.close()
        ctx = b.new_context(viewport={"width": 1280, "height": 800}); pg = ctx.new_page(); pg.goto(url + "?amount=x"); pg.wait_for_timeout(600)
        cc["bad_amount_value"] = pg.input_value("#c-amount"); cc["bad_amount_err_visible"] = pg.locator(".cerr").is_visible(); cc["bad_amount_result"] = pg.inner_text("#c-result"); ctx.close()
        for vw_, vh_ in ((390, 844), (360, 740)):
            ctx = b.new_context(viewport={"width": vw_, "height": vh_}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = ctx.new_page(); pg.goto(url + "?amount=500&from=2015"); pg.add_style_tag(content=".proto{display:none}"); pg.wait_for_timeout(600)
            cc[f"card_above_anchor_{vw_}"] = pg.evaluate("""() => { const c = document.getElementById('calc').getBoundingClientRect(), a = document.querySelector('.ad.anchor').getBoundingClientRect();
                return {card_top: Math.round(c.top), card_bottom: Math.round(c.bottom), anchor_top: Math.round(a.top), ok: c.top >= 0 && c.bottom <= a.top}; }""")
            pg.screenshot(path=f"{pdir}/prod-{vw_}.png"); ctx.close()
        cc["page_errors"] = [x for x in errs if "favicon" not in x.lower()]; res[f"{page_file}:calc"] = cc
  b.close()
for k, v in res.items(): print(k, json.dumps(v, ensure_ascii=False))

# ---- verdicts: every expected condition becomes a recorded failure ----
FAILS = []
def fail(key, name, detail): FAILS.append((key, name, detail))
def expect(key, name, ok, detail=""):
    if not ok: fail(key, name, detail)
EXPECT_ERR = os.environ.get("CHECK_EXPECT_ERR", "Choose two different dates.")  # overridden only to prove the script can fail
N = 0
for key, v in res.items():
    pgf, _, part = key.partition(":")
    if "figs" in v:
        expect(key, "no horizontal overflow", v["overflow"] is False)
        expect(key, "font loaded", v["font"] is True)
        expect(key, "no console errors", v["errors"] == [], v["errors"])
        expect(key, "table caption visible", (v["table_caption_visible"] or {}).get("ok") is True, v["table_caption_visible"])
        if "images_ok" in v:
            a, b_ = v["images_ok"].split("/"); expect(key, "every image at its exact size", a == b_ and int(b_) > 0, v["images_ok"])
            expect(key, "menu clear of anchor ad", v["menu_clear"] is True)
            expect(key, "tap targets >= 42px", v["targets_min"] >= 42, v["targets_min"])
            expect(key, "strips inside viewport", all(s[2] for s in v["strips"]), v["strips"])
        if "tooltip_closes" in v: expect(key, "tooltip closes", v["tooltip_closes"] is True)
        if part.startswith("phone"): expect(key, "anchor ad visible at first sight", any(x[0] == "ad anchor" and x[1] > 0 for x in v["first_sight_ads"]), v["first_sight_ads"])
    if part.startswith("r25_"):
        for f_, gap in v["gaps"]: expect(key, f"strip({f_}) to next ad label >= 48px", gap >= 48, gap)
        for f_, hit in v["menu_over_ad"]: expect(key, f"open menu({f_}) covers no ad", hit is False)
        for f_, clear in v.get("anchor_clear", []): expect(key, f"strip({f_}) can sit 48px above anchor ad", clear >= 48, clear)
    if part.startswith("red_state"): expect(key, "red state clear of anchor ad", v["fully_visible"] is True, v)
    if part == "static":
        expect(key, "HTML under 100 KB", v["under_100kb"] is True, v["html_kb"]); expect(key, "banned_phrases empty", v["banned_phrases"] == [], v["banned_phrases"])
    if part == "ranking":
        expect(key, "no console errors", v["errors"] == [], v["errors"])
        for k_, d in v["switch_keys"].items():
            expect(key, f"visible .hbars data-m == {k_}", d["hbars_visible"] == [k_], d["hbars_visible"])
            expect(key, f"lead-{k_} fill == --hl", isinstance(d["lead_fill"], list) and d["lead_fill"][2] is True, d["lead_fill"])
        ms = v["marker_rule_synthetic"]; expect(key, "small-unit marker takes --hl (synthetic)", isinstance(ms, list) and ms[2] is True, ms)
        expect(key, "hidden .hbars skipped in image", v["hidden_measure_not_drawn"]["visible_hbars"] == [list(v["switch_keys"])[-1]] and not v["hidden_measure_not_drawn"]["drawn_has_gdp_words"], v["hidden_measure_not_drawn"])
        expect(key, "share-image credit == data-source", v["credit_is_data_source"] is True, v["drawn_source_line"])
        expect(key, "after-switch images 1080x1350", list(v["after_switch_map_size"]) == [1080, 1350] and list(v["after_switch_rank_size"]) == [1080, 1350])
        expect(key, "per-measure titles present", all(x for kk, x in v.items() if kk.startswith("title_")))
        expect(key, "arrow keys change the switch", v["keyboard"]["before"] != v["keyboard"]["after"] and v["keyboard"]["focused"].startswith("m:"), v["keyboard"])
    if part == "tablescroll":
        for w_, lst in v.items():
            for cls_, sw_, cw_ in lst: expect(key, f"no horizontal table scroll at {w_}", sw_ <= cw_, [cls_, sw_, cw_])
    if part == "calc":
        expect(key, "1,00,000 gives a rupee result, no NaN", v["has_rupee_no_nan"] is True, v["result"])
        expect(key, "same date gives the exact error message", v["err_visible"] and v["err_text"] == EXPECT_ERR, v["err_text"])
        expect(key, "From and To offer the same options", v["same_options"] is True)
        expect(key, "reverse is not an error and gives less than the amount", v["rev_err_visible"] is False and v["rev_value"] < 100, [v["rev_sentence"], v["rev_value"]])
        expect(key, "reverse sentence runs from the later date to the earlier", "Dec 2025 =" in v["rev_sentence"] and v["rev_sentence"].rstrip().endswith("in 2013"), v["rev_sentence"])
        expect(key, "average inflation shown both ways", v["fwd_rate"].startswith("Average inflation ") and v["rev_rate"].startswith("Average inflation ") and "-" not in v["rev_rate"], [v["fwd_rate"], v["rev_rate"]])
        expect(key, "swap button: 44px, labelled", min(v["swap_size"]) >= 44 and v["swap_label"] == "Swap dates", [v["swap_size"], v["swap_label"]])
        expect(key, "swap exchanges the dates and the result", v["after_swap"] == v["from_options"][:2] and v["swap_value"] > 100, [v["after_swap"], v["swap_value"]])
        expect(key, "URL keeps amount, from and to", all(x in v["url_after_reverse"] for x in ("amount=100", "from=2025-12", "to=2013")), v["url_after_reverse"])
        expect(key, "?from=2025-12&to=2013 prefill", v["query_rev"][:2] == ["2025-12", "2013"] and "in 2013" in v["query_rev"][2], v["query_rev"])
        expect(key, "empty amount message", v["empty_err"] == "Enter an amount above zero.", v["empty_err"])
        expect(key, "card height stable", v["card_height_stable"] is True, [v["card_error_state_h"], v["card_ok_state_h"], v["card_empty_state_h"]])
        expect(key, "?amount=500&from=2015 prefill", v["query_amount"] == "500" and v["query_from"] == "2015" and "₹" in v["query_result"], [v["query_amount"], v["query_from"], v["query_result"]])
        expect(key, "?amount=x gives defaults, no error", v["bad_amount_value"] == "100" and v["bad_amount_err_visible"] is False and "₹" in v["bad_amount_result"], [v["bad_amount_value"], v["bad_amount_err_visible"]])
        for w_ in (390, 360): expect(key, f"card above anchor ad at {w_}", v[f"card_above_anchor_{w_}"]["ok"] is True, v[f"card_above_anchor_{w_}"])
        expect(key, "no page errors", v["page_errors"] == [], v["page_errors"])
    N += 1
print(f"\nSUMMARY: {N} result groups checked, {len(FAILS)} failure(s)")
for f in FAILS: print("FAIL", f[0], "|", f[1], "|", json.dumps(f[2], ensure_ascii=False)[:300])
sys.exit(1 if FAILS else 0)
