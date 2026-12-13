import asyncio, re
from playwright.async_api import async_playwright
BASE="http://localhost:8766/index.html"
BR="&broker=ws://localhost:8888"
errs=[]
MQ=open('tests/mqtt.min.js').read()
async def newpage(b,name,vp=None):
    ctx=await b.new_context(viewport=vp or {"width":390,"height":800})
    await ctx.route("**/mqtt.min.js", lambda r: r.fulfill(body=MQ, content_type="application/javascript"))
    await ctx.route(re.compile(r"https://(fonts|cdnjs|www\.youtube).*"), lambda r: r.abort())
    pg=await ctx.new_page()
    pg.on("pageerror",lambda e:errs.append(f"{name}: {e}"))
    return pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        tv=await newpage(b,"tv",{"width":1600,"height":900})
        await tv.goto(BASE+"?rolle=tv"+BR); await tv.click("#go")
        await tv.wait_for_selector("text=Handys können sich verbinden",timeout=10000)
        code=(await tv.inner_text(".mid b")).split()[-1]; print("code",code)
        pl=[]
        for n,t in [("Anna",0),("Cleo",1)]:
            pg=await newpage(b,n); await pg.goto(f"{BASE}?rolle=spieler&r={code}{BR}")
            await pg.wait_for_selector("#pname",timeout=15000); await pg.fill("#pname",n); await pg.click(f'button[name=team][value="{t}"]'); pl.append(pg)
        mod=await newpage(b,"mod"); await mod.goto(f"{BASE}?rolle=mod&r={code}{BR}")
        await mod.wait_for_selector("#pin",timeout=15000); await mod.fill("#pin","2412"); await mod.click("form button"); await mod.wait_for_selector(".mp",timeout=10000)
        await pl[0].wait_for_selector("#buzz"); await tv.wait_for_timeout(500)
        print("lobby:", (await tv.inner_text(".teams")).replace("\n"," | "))
        await mod.click('nav button:has-text("Brett")'); await mod.locator('.mp-grid button').nth(2).click()
        await mod.click('button:has-text("Buzzer freigeben")'); await pl[1].wait_for_selector("#buzz:not([disabled])",timeout=5000)
        await pl[1].dispatch_event("#buzz","pointerdown"); await pl[0].dispatch_event("#buzz","pointerdown")
        await mod.wait_for_selector(".mp-buzz",timeout=5000); print("buzz:", await mod.inner_text(".mp-buzz"))
        await mod.click('button:has-text("Richtig")'); await tv.wait_for_timeout(500); print("scores:", (await tv.inner_text(".top")).replace("\n"," "))
        # TV reload -> phones should reconnect
        await tv.reload(); await tv.click("#go"); await tv.wait_for_timeout(9000)
        print("after reload lobby/screen:", (await tv.inner_text(".stage"))[:80].replace("\n"," "))
        await mod.click('button:has-text("Zurück zum Brett")'); await tv.wait_for_timeout(800)
        print("mod works after reload:", await tv.locator(".board").count()==1)
        await pl[0].screenshot(path="tests/out/r_p0.png")
        await b.close()
    print("ERRORS:", "\n".join(errs) or "none")
asyncio.run(main())
