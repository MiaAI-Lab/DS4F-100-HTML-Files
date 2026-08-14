import asyncio, os
from playwright.async_api import async_playwright

BASE="/home/zurih/MiaAI_Lab/llm_tests/DS4F-0731/design-100"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox","--disable-gpu"])
        page=await b.new_page(viewport={"width":1280,"height":800})
        errs=[]; page.on("pageerror",lambda e:errs.append(str(e)))
        await page.goto("file://"+os.path.join(BASE,"066-marble-ink.html"))
        await page.wait_for_timeout(400)
        # clear bath, lay ONE clean black drop centre
        await page.click("#reset")
        await page.wait_for_timeout(300)
        await page.mouse.click(640,360)
        await page.wait_for_timeout(1000)   # let it bloom a little
        def stats():
            return page.evaluate("""() => {
              const c=document.getElementById('bath'); const g=c.getContext('2d');
              const w=c.width,h=c.height; const img=g.getImageData(0,0,w,h).data;
              const y0=Math.floor(h*0.40), y1=Math.floor(h*0.62), x0=Math.floor(w*0.30), x1=Math.floor(w*0.78);
              let rowvar=0, rowdiff=0, coldiff=0, n=0;
              for(let y=y0;y<y1;y++){
                let rm=0; for(let x=x0;x<x1;x++){const i=(y*w+x)*4; rm+=img[i]>img[i+1]?img[i]:img[i+1];}
                rowvar += rm*rm; // placeholder -> replace below
              }
              // proper measures
              let wx2=0, wy2=0;
              for(let y=y0;y<y1-2;y+=2){
                let d1=0,d2=0;
                for(let x=x0;x<x1-2;x+=2){
                  const i=(y*w+x)*4, brighty=img[i]>img[i+1]?img[i]:img[i+1];
                  const iy=(y+2)*w+x, bright1=img[iy]>img[iy+1]?img[iy]:img[iy+1];
                  const ix=y*w+x+2, bright2=img[ix]>img[ix+1]?img[ix]:img[ix+1];
                  d1+=Math.abs(bright1-brighty); d2+=Math.abs(bright2-brighty);
                }
                wx2+=d2; wy2+=d1;
              }
              // row-band variance (across lines) and within-row streak smoothness
              let rowmeans=[];
              for(let y=y0;y<y1;y+=3){let s=0,cn=0; for(let x=x0;x<x1;x+=3){const i=(y*w+x)*4; s+=img[i]>img[i+1]?img[i]:img[i+1]; cn++} rowmeans.push(s/cn);}
              let mr=0; rowmeans.forEach(v=>mr+=v); mr/=rowmeans.length;
              let rb=0; rowmeans.forEach(v=>rb+=(v-mr)*(v-mr)); rb=Math.sqrt(rb/rowmeans.length);
              // fraction of inked pixels
              let ink=0,tt=0; for(let y=y0;y<y1;y+=2)for(let x=x0;x<x1;x+=2){const i=(y*w+x)*4; tt++; if((img[i]>img[i+1]?img[i]:img[i+1])>120) ink++;}
              return {xdiff:Math.round(wx2), ydiff:Math.round(wy2), rowband:Math.round(rb), inkPct:Math.round(100*ink/tt), n:(y1-y0)*(x1-x0)};
            }""")
        before=await stats()
        # horizontal comb: drag left->right across the drop region
        await page.click("#toolComb")
        await page.wait_for_timeout(150)
        await page.mouse.move(340,430)
        await page.mouse.down()
        for k in range(1,17):
            await page.mouse.move(340+40*k, 430, steps=1)
            await page.wait_for_timeout(30)
        await page.mouse.up()
        await page.wait_for_timeout(3800)   # let rake complete
        after=await stats()
        print("before:",before)
        print("after :",after)
        print("-> xdiff(along-comb, lower=smoother streaks) before/after:",before["xdiff"],"/",after["xdiff"])
        print("-> ydiff(across, higher=banding) before/after:",before["ydiff"],"/",after["ydiff"])
        print("-> ink%:",before["inkPct"],"->",after["inkPct"], " errs:",errs[:3])
        await b.close()
asyncio.run(main())
