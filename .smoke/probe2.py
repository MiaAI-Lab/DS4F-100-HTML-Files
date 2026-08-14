import asyncio, json, os
from playwright.async_api import async_playwright

BASE = "/home/zurih/MiaAI_Lab/llm_tests/DS4F-0731/design-100"
PROBE = """(a) => { const sel=a.sel,x=a.x,y=a.y;
  const c=document.querySelector(sel); const g=c.getContext('2d');
  const rect=c.getBoundingClientRect(); const w=c.width,h=c.height;
  let lit=0,total=0,sum=0,max=0;
  const step=Math.max(2,Math.floor(w/64));
  for(let py=0;py<h;py+=step)for(let px=0;px<w;px+=step){
    const d=g.getImageData(px,py,1,1).data; total++;
    sum+=d[0]+d[1]+d[2]; const mx=Math.max(d[0],d[1],d[2]);
    if(mx>20)lit++; if(mx>max)max=mx;
  }
  return {w,h,lit,total,mean:Math.round(sum/total/3),max};
}"""

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox","--disable-gpu"])
        page=await b.new_page(viewport={"width":1280,"height":800})
        errs=[]; page.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
        page.on("pageerror",lambda e: errs.append("PE:"+str(e)))

        # ---- 066 ----
        await page.goto("file://"+os.path.join(BASE,"066-marble-ink.html"))
        await page.wait_for_timeout(800)
        p0=await page.evaluate(PROBE,{"sel":"#bath","x":640,"y":360})
        for (cx,cy) in [(380,300),(560,240),(700,360),(300,420),(820,300)]:
            await page.mouse.click(cx,cy)
        await page.wait_for_timeout(900)
        await page.click("#toolComb")
        await page.wait_for_timeout(150)
        for (x0,y0,x1,y1) in [(300,350,900,300),(280,420,860,520)]:
            await page.mouse.move(x0,y0); await page.mouse.down()
            for k in range(1,13):
                await page.mouse.move(x0+(x1-x0)*k/12, y0+(y1-y0)*k/12, steps=1)
                await page.wait_for_timeout(25)
            await page.mouse.up()
            await page.wait_for_timeout(2400)
        p1=await page.evaluate(PROBE,{"sel":"#bath","x":640,"y":360})
        print("066 canvas:",p0["w"],"x",p0["h"])
        print("066 pre-comb  lit%:",round(100*p0["lit"]/p0["total"],1),"mean:",p0["mean"])
        print("066 post-comb lit%:",round(100*p1["lit"]/p1["total"],1),"mean:",p1["mean"])
        # horizontal streak-direction check: variance of row means (comb produces banding)
        band=await page.evaluate("""() => {
          const c=document.getElementById('bath'); const g=c.getContext('2d');
          const w=c.width,h=c.height;
          const rows=[]; const step=Math.max(4,Math.floor(h/90));
          for(let y=0;y<h;y+=step){let s=0,n=0;
            for(let x=0;x<w;x+=Math.max(4,Math.floor(w/120))){const d=g.getImageData(x,y,1,1).data; s+=d[0]+d[1]+d[2]; n++;}
            rows.push(s/n);}
          let mean=0; rows.forEach(r=>mean+=r); mean/=rows.length;
          let varz=0; rows.forEach(r=>varz+=(r-mean)*(r-mean)); varz/=rows.length;
          return {rows:rows.length,varz:Math.round(varz)};
        }""")
        print("066 vertical band variance (more = more marbling):",band)
        print("066 errs:",errs[:4])
        await page.close()

        # ---- 070 ----
        page=await b.new_page(viewport={"width":1280,"height":800})
        errs2=[]; page.on("console",lambda m: errs2.append(m.text) if m.type=="error" else None)
        page.on("pageerror",lambda e: errs2.append("PE:"+str(e)))
        await page.goto("file://"+os.path.join(BASE,"070-solar-toy.html"))
        await page.wait_for_timeout(900)
        await page.click("#play")
        await page.wait_for_timeout(400)
        cands=await page.evaluate("""() => {
          const c=document.getElementById('orr'); const g=c.getContext('2d');
          const r=c.getBoundingClientRect(); const w=c.width,h=c.height;
          const step=Math.max(3,Math.floor(w/140)); let out=[];
          for(let y=0;y<h;y+=step)for(let x=0;x<w;x+=step){
            const d=g.getImageData(x,y,1,1).data;
            const mx=Math.max(d[0],d[1],d[2]);
            const warm = d[0]>225&&d[1]>185&&d[2]<165;
            if(mx>150&&!warm){out.push({x:x/w*r.width,y:y/h*r.height});}
          }
          const keep=[];
          for(const o of out){ let ok=true;
            for(const k of keep){ if(Math.hypot(o.x-k.x,o.y-k.y)<80) ok=false; }
            if(ok) keep.push(o);
            if(keep.length>=7) break;
          }
          return keep;
        }""")
        got=None
        for cand in cands:
            await page.mouse.click(cand["x"],cand["y"])
            await page.wait_for_timeout(1200)
            if await page.evaluate("document.getElementById('card').classList.contains('open')"):
                got=cand; break
        print("070 bright spots:",len(cands))
        print("070 card opened:",got is not None)
        if got:
            print("070 pname:",await page.text_content("#pName"),"| period:",await page.text_content("#pPeriod"),
                  "| size:",await page.text_content("#pSize"),"| fact:",(await page.text_content("#pFact"))[:80])
        # then drag-view + zoom sanity, reopen check
        await page.mouse.move(640,400); await page.mouse.down()
        for k in range(6): await page.mouse.move(640+k*26,400,steps=2); await page.wait_for_timeout(25)
        await page.mouse.up()
        await page.evaluate("window.dispatchEvent(new WheelEvent('wheel',{deltaY:-500,clientX:640,clientY:400}))")
        await page.wait_for_timeout(400)
        print("070 errs:",errs2[:4])
        await b.close()
asyncio.run(main())
