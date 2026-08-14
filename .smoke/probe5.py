import asyncio, os
from playwright.async_api import async_playwright

SRC=r"""
() => {
  const W=240,H=160;
  const c=document.createElement('canvas'); c.width=W; c.height=H;
  const g=c.getContext('2d');
  g.fillStyle='#444'; g.fillRect(0,0,W,H);
  // bright vertical bar at x=60..66 spanning y 30..130  -> after horizontal shear should smear horizontally
  g.fillStyle='#fff';
  g.fillRect(60,30,6,100);
  const d=16,sigma=6,stepY=3,amp=70;
  for(let p=0;p<12;p++){                       // progressive increments like the page
    const A=amp*((p+1)/12);
    for(let ly=-H/2;ly<H/2;ly+=stepY){
      let nd=((ly%d)+d)%d-d/2; if(nd<0)nd=-nd;
      const w=Math.exp(-(nd*nd)/(2*sigma*sigma));
      const s=A*w;
      if(s<0.3) continue;
      g.drawImage(c, Math.max(-W/2,-W/2-s), ly+H/2, W, stepY, -W/2, ly+H/2, W, stepY);
    }
  }
  const img=g.getImageData(0,0,W,H).data;
  const row=Math.floor(H/2)+8;                  // sample near a needle line (ly=0)
  let first=-1,last=-1;
  for(let x=0;x<W;x++){ const i=(row*W+x)*4; if(img[i]<180){ if(first<0)first=x; last=x; } }
  return {first,last,width:last-first+1};
}
"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox","--disable-gpu"])
        page=await b.new_page()
        r=await page.evaluate(SRC)
        print("test: dark-free horizontal span at row ~needle:",r, " (bar was 6px wide; stretched width should be >60 if shear works)")
        await b.close()
asyncio.run(main())
