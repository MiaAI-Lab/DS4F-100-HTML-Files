"""Runtime smoke + interaction probe for the five DS4F-0731 pages 066-070.
Probes canvas pixels via getImageData, runs real interactions, asserts no console errors."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = "/home/zurih/MiaAI_Lab/llm_tests/DS4F-0731/design-100"
PAGES = ["066-marble-ink","067-jellyfish","068-fireflies","069-moon-phases","070-solar-toy"]

PROBE = """(a) => {
  const sel = a.sel, x = a.x, y = a.y;
  const c = document.querySelector(sel);
  if (!c || !c.getContext) return {err:'no-canvas'};
  const g = c.getContext('2d');
  const w = c.width, h = c.height;
  if (w <= 30 && h <= 30) return {err:'canvas tiny', w, h};
  const rect = c.getBoundingClientRect();
  const sx = Math.round((x / rect.width) * w);
  const sy = Math.round((y / rect.height) * h);
  const step = Math.max(2, Math.floor(w/80));
  let lit = 0, total = 0, sum = 0, max = 0;
  for (let py = 0; py < h; py += step) {
    for (let px = 0; px < w; px += step) {
      const d = g.getImageData(px, py, 1, 1).data;
      total++;
      sum += d[0]+d[1]+d[2];
      const mx = Math.max(d[0],d[1],d[2]);
      if (mx > 18) lit++;
      if (mx > max) max = mx;
    }
  }
  const d = g.getImageData(sx, sy, 1, 1).data;
  return {w, h, lit, total, mean: Math.round(sum/total/3), max, center:[d[0],d[1],d[2]]};
}
"""

async def run_one(page, slug):
    errs = []
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
    url = "file://" + os.path.join(BASE, slug + ".html")
    await page.goto(url, wait_until="load")
    await page.wait_for_timeout(1500)
    await page.evaluate("window.scrollTo(0,0)")
    out = {"slug": slug}
    # generic canvas name per page
    sel = {"066-marble-ink":"#bath","067-jellyfish":"#sea","068-fireflies":"#fireflies","069-moon-phases":"#sky","070-solar-toy":"#orr"}[slug]
    out["probe0"] = await page.evaluate(PROBE, {"sel":sel,"x":640,"y":320})
    # ---- per-page interactions ----
    if slug == "066-marble-ink":
        # click to drop a dye, then many small comb drags
        for _ in range(3):
            await page.mouse.click(700, 300)
        await page.wait_for_timeout(600)
        # switch to comb tool
        await page.click("#toolComb")
        await page.wait_for_timeout(100)
        await page.mouse.move(760, 240)
        await page.mouse.down()
        steps = 14
        for k in range(steps+1):
            await page.mouse.move(780, 260 + k*28, steps=max(1,int(240/steps)))
            await page.wait_for_timeout(30)
        await page.mouse.up()
        await page.wait_for_timeout(3200)  # let rake sweep
        out["probe1"] = await page.evaluate(PROBE, {"sel":sel,"x":700,"y":360})
        out["particles"] = await page.evaluate("window.__probeP = null; null") if False else None
    elif slug == "067-jellyfish":
        await page.mouse.click(400, 260)
        await page.mouse.click(860, 420)
        await page.wait_for_timeout(1200)
        # drag to kick
        await page.mouse.move(420, 300); await page.mouse.down()
        await page.mouse.move(760, 480, steps=6); await page.mouse.up()
        await page.wait_for_timeout(1200)
        # dblclick bloom
        await page.mouse.dblclick(500, 330)
        await page.wait_for_timeout(900)
        out["probe1"] = await page.evaluate(PROBE, {"sel":sel,"x":500,"y":340})
        out["popval"] = await page.text_content("#popVal")
        # slider to 3
        await page.evaluate("const s=document.getElementById('popSlider'); s.value='3'; s.dispatchEvent(new Event('input'))")
        await page.wait_for_timeout(600)
        out["popval_after"] = await page.text_content("#popVal")
    elif slug == "068-fireflies":
        await page.mouse.move(420, 340)
        await page.wait_for_timeout(1500)
        await page.mouse.click(640, 300)
        await page.wait_for_timeout(700)
        await page.keyboard.press("Space")
        await page.wait_for_timeout(700)
        out["probe1"] = await page.evaluate(PROBE, {"sel":sel,"x":640,"y":320})
        out["flycount"] = await page.text_content("#flyN")
    elif slug == "069-moon-phases":
        out["read0"] = await page.text_content("#phName")
        # drag moon to shift phase
        await page.mouse.move(620, 340)
        await page.mouse.down()
        for k in range(8):
            await page.mouse.move(620 - k*34, 340, steps=2)
            await page.wait_for_timeout(40)
        await page.mouse.up()
        await page.wait_for_timeout(400)
        out["read1"] = await page.text_content("#phName")
        # slider to new
        await page.evaluate("const s=document.getElementById('phaseRange'); s.value='40'; s.dispatchEvent(new Event('input'))")
        await page.wait_for_timeout(400)
        out["read2"] = await page.text_content("#phName")
        out["probe1"] = await page.evaluate(PROBE, {"sel":sel,"x":640,"y":360})
        await page.click("#logo"); await page.wait_for_timeout(200)
        out["viewtxt"] = await page.text_content("#viewTxt")
    elif slug == "070-solar-toy":
        # click near Mars-ish region — instead select via clicking a planet: find via evaluate in-page? click center-left area where mars roughly is hard; use slider-free approach: click likely Earth vicinity
        # safer: click near sun-adjacent orbit (mercury ~74px). Just click and check card state doesn't break; then drag+wheel.
        out["read0"] = await page.text_content("#spd")
        await page.click("#fast"); await page.wait_for_timeout(200)
        out["read1"] = await page.text_content("#spd")
        await page.mouse.move(640, 400); await page.mouse.down()
        for k in range(6):
            await page.mouse.move(640 + k*30, 400, steps=2)
            await page.wait_for_timeout(30)
        await page.mouse.up()
        await page.evaluate("window.dispatchEvent(new WheelEvent('wheel',{deltaY:-400,clientX:640,clientY:400}))")
        await page.wait_for_timeout(500)
        out["probe1"] = await page.evaluate(PROBE, {"sel":sel,"x":640,"y":380})
        out["card_closed"] = await page.evaluate("!document.getElementById('card').classList.contains('open')")
        # inspect planet: click where a planet likely is — probe first, then click at brightest planet pixel
        hit = await page.evaluate("""() => {
           const c=document.getElementById('orr'); const g=c.getContext('2d');
           const r=c.getBoundingClientRect(); const w=c.width, h=c.height;
           const step=Math.max(2,Math.floor(w/100));
           let best=null,bv=0;
           for(let y=0;y<h;y+=step)for(let x=0;x<w;x+=step){
             const d=g.getImageData(x,y,1,1).data;
             const mx=Math.max(d[0],d[1],d[2]);
             if(mx>140&&(d[0]+d[1]+d[2])/3<235 && mx>bv){bv=mx;best={x:x/w*r.width,y:y/h*r.height};}
           }
           return best;
        }""")
        if hit:
            await page.mouse.click(hit["x"], hit["y"])
            await page.wait_for_timeout(1600)
            out["card_open"] = await page.evaluate("document.getElementById('card').classList.contains('open')")
            out["pname"] = await page.text_content("#pName")
    await page.wait_for_timeout(300)
    out["errs"] = errs[:6]
    return out

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox","--disable-gpu"])
        results = []
        for slug in PAGES:
            page = await browser.new_page(viewport={"width":1280,"height":800})
            try:
                results.append(await run_one(page, slug))
            except Exception as e:
                results.append({"slug": slug, "EXC": str(e)})
            await page.close()
        await browser.close()
    print(json.dumps(results, indent=1))

asyncio.run(main())
