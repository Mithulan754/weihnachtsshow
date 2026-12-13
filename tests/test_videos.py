import asyncio
from playwright.async_api import async_playwright
BASE="http://localhost:8766/index.html"; errs=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx=await b.new_context(viewport={"width":1600,"height":900})
        ed=await ctx.new_page(); await ed.goto(BASE+"?rolle=editor")
        await ed.fill('[data-p="media.panto"]','ptest.webm'); await ed.click('[data-t="panto"]'); await ed.fill('[data-p="panto.sec"]','10')
        tv=await ctx.new_page(); tv.on("pageerror",lambda e:errs.append(str(e)))
        await tv.goto(BASE+"?rolle=tv&test=1"); await tv.click("#go"); await tv.wait_for_timeout(1500)
        mod=await ctx.new_page(); mod.on("pageerror",lambda e:errs.append("mod "+str(e)))
        await mod.goto(BASE+"?rolle=mod&r=TEST&test=1"); await mod.fill("#pin","2412"); await mod.click("form button"); await mod.wait_for_selector(".mp")
        await tv.bring_to_front()
        await mod.click('button:has-text("Intro abspielen")'); await tv.wait_for_timeout(500); await tv.screenshot(path="tests/out/v_intro.png")
        await tv.wait_for_timeout(3200); print("after missing intro ->", await tv.locator(".board").count()==1)
        await mod.click('nav button:has-text("Pantomime")'); await mod.click('button:has-text("starten")'); await tv.wait_for_timeout(1500)
        st=await tv.evaluate("(()=>{const v=document.getElementById('vpanto');return {t:v.currentTime.toFixed(1),dur:v.duration,show:v.classList.contains('show'),paused:v.paused,vol:v.volume}})()")
        print("panto video:",st); await tv.screenshot(path="tests/out/v_panto.png")
        await tv.wait_for_timeout(9000)
        st=await tv.evaluate("(()=>{const v=document.getElementById('vpanto');return {t:v.currentTime.toFixed(1),show:v.classList.contains('show'),ended:v.ended}})()")
        print("at end:",st)
        await tv.wait_for_timeout(3500)
        print("hidden after:", await tv.evaluate("!document.getElementById('vpanto').classList.contains('show')"))
        await tv.screenshot(path="tests/out/v_after.png")
        await b.close()
    print("ERRORS:", errs or "none")
asyncio.run(main())
