import asyncio, os
from playwright.async_api import async_playwright
BASE="/home/zurih/MiaAI_Lab/llm_tests/DS4F-0731/design-100"
CHARS=" .:-=+*#%@"

async def ascii_bath(page, cols=72, rows=30, y0=0.15, y1=0.85, x0=0.1, x1=0.9):
    art = await page.evaluate("""(a) => {
      const c=document.getElementById('bath'); const g=c.getContext('2d');
      const w=c.width,h=c.height;
      const x0=Math.floor(w*a.x0), x1=Math.floor(w*a.x1), y0=Math.floor(h*a.y0), y1=Math.floor(h*a.y1);
      const img=g.getImageData(x0,y0,x1-x0,y1-y0).data;
      const CW=a.cols, CH=a.rows;
      let out=[];
      for(let yy=0;yy<CH;yy++){
        let line='';
        for(let xx=0;xx<CW;xx++){
          const px=Math.min(x1-x0-1,Math.floor((xx+0.5)*(x1-x0)/CW));
          const py=Math.min(y1-y0-1,Math.floor((yy+0.5)*(y1-y0)/CH));
          const i=(py*(x1-x0)+px)*4;
          const br=(img[i]+img[i+1]+img[i+2])/3;
          // darkness: cream ~240 dark => 0
          const idx=Math.max(0,Math.min(9,Math.round((255-br)/255*9)));
          line+=a.CHARS[idx];
        }
        out.push(line);
      }
      return out.join('\\n');
    }""", {"cols":cols,"rows":rows,"y0":y0,"y1":y1,"x0":x0,"x1":x1,"CHARS":CHARS})
    print(art)

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox","--disable-gpu"])
        page=await b.new_page(viewport={"width":1280,"height":800})
        errs=[]; page.on("pageerror",lambda e:errs.append(str(e)))
        await page.goto("file://"+os.path.join(BASE,"066-marble-ink.html"))
        await page.wait_for_timeout(700)
        await page.click("#reset")
        await page.wait_for_timeout(250)
        await page.mouse.click(640,360)     # black drop centre
        await page.wait_for_timeout(2200)   # let it bloom
        print("=== BEFORE (single drop, boot drops cleared) ===")
        await ascii_bath(page)
        await page.click("#toolComb")
        await page.wait_for_timeout(120)
        # horizontal comb right across the middle
        await page.mouse.move(300,470); await page.mouse.down()
        for k in range(1,19):
            await page.mouse.move(300+40*k,470,steps=1); await page.wait_for_timeout(28)
        await page.mouse.up()
        await page.wait_for_timeout(4500)
        print("=== AFTER horizontal comb (drag y=470) ===")
        await ascii_bath(page)
        # vertical comb through the middle (perpendicular), to see both dirs
        await page.mouse.move(600,300); await page.mouse.down()
        for k in range(1,19):
            await page.mouse.move(600,300+26*k,steps=1); await page.wait_for_timeout(28)
        await page.mouse.up()
        await page.wait_for_timeout(4500)
        print("=== AFTER vertical comb (x=600) ===")
        await ascii_bath(page)
        print("errs:",errs[:3])
        await b.close()
asyncio.run(main())
