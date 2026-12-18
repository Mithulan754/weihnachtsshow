import asyncio, sys
from playwright.async_api import async_playwright
BASE="http://localhost:8766/index.html"
errs=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={"width":1600,"height":900})
        def watch(pg,name):
            pg.on("pageerror",lambda e:errs.append(f"{name}: {e}"))
            pg.on("console",lambda m: errs.append(f"{name} console: {m.text}") if m.type=="error" else None)
        home=await ctx.new_page(); watch(home,"home")
        await home.goto(BASE); await home.screenshot(path="tests/out/0home.png")
        ed=await ctx.new_page(); watch(ed,"editor"); await ed.goto(BASE+"?rolle=editor")
        await ed.click('[data-t="jeo"]'); await ed.screenshot(path="tests/out/0editor.png",full_page=True)
        # change team name
        await ed.click('[data-t="allg"]'); await ed.fill('[data-p="teams.0.name"]','Team Rudolph')
        tv=await ctx.new_page(); watch(tv,"tv")
        await tv.goto(BASE+"?rolle=tv&test=1"); await tv.click("#go"); await tv.wait_for_timeout(300)
        pl=[]
        for i,(n,t) in enumerate([("Anna",0),("Ben",0),("Cleo",1),("Dani",1)]):
            pg=await ctx.new_page(); await pg.set_viewport_size({"width":390,"height":800}); watch(pg,n)
            await pg.goto(BASE+"?rolle=spieler&r=TEST&test=1"); await pg.wait_for_selector("#pname",timeout=5000)
            await pg.fill("#pname",n); await pg.click(f'button[name=team][value="{t}"]'); pl.append(pg)
        await tv.wait_for_timeout(500); await tv.screenshot(path="tests/out/1lobby.png")
        mod=await ctx.new_page(); await mod.set_viewport_size({"width":390,"height":844}); watch(mod,"mod")
        await mod.goto(BASE+"?rolle=mod&r=TEST&test=1"); await mod.fill("#pin","2412"); await mod.click("form button")
        await mod.wait_for_selector(".mp",timeout=5000)
        # lobby buzz test
        await pl[0].dispatch_event("#buzz","pointerdown"); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/2flash.png")
        async def cmd(o):
            import json
            await mod.click(f"[data-cmd='{json.dumps(o,separators=(',',':'))}']" if False else f'button:has-text("{o}")')
        await mod.click('nav button:has-text("Brett")'); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/3board.png")
        # normal clue: Schweiz 100 (ci=2,i=0)
        await mod.locator('.mp-grid button').nth(2).click(); await tv.wait_for_timeout(200)
        await mod.click('button:has-text("Buzzer freigeben")'); await pl[2].wait_for_selector("#buzz:not([disabled])")
        await pl[2].dispatch_event("#buzz","pointerdown"); await pl[0].dispatch_event("#buzz","pointerdown") if await pl[0].query_selector("#buzz") else None
        await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/4buzz.png"); await mod.screenshot(path="tests/out/4mod.png",full_page=True)
        await mod.click('button:has-text("Falsch")'); await tv.wait_for_timeout(150)
        await mod.click('button:has-text("andere Team")'); await pl[0].wait_for_selector("#buzz:not([disabled])")
        locked = await pl[2].query_selector("#buzz[disabled]"); print("team1 locked:", bool(locked))
        await pl[0].dispatch_event("#buzz","pointerdown"); await tv.wait_for_timeout(150)
        await mod.click('button:has-text("Richtig")'); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/5right.png")
        await mod.click('button:has-text("Zurück zum Brett")')
        # Schätzfrage (ci=1,i=2 -> index 2*5+1)
        await mod.locator('.mp-grid button').nth(2*5+1).click()
        await mod.click('button:has-text("Schätzungen freigeben")'); await pl[1].wait_for_selector("#inp")
        await pl[1].fill("#inp","4500"); await pl[1].click("form button"); await pl[3].fill("#inp","4000"); await pl[3].click("form button")
        await tv.wait_for_timeout(200); await mod.click('button:has-text("Auflösen")'); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/6est.png")
        await mod.click('button:has-text("Zurück zum Brett")')
        # emoji (ci=3,i=1)
        await mod.locator('.mp-grid button').nth(1*5+3).click(); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/7emoji.png")
        await mod.click('button:has-text("Antwort auf dem TV")'); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/7emoji2.png")
        await mod.click('button:has-text("Zurück zum Brett")'); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/8board2.png")
        # Duell
        await mod.click('nav button:has-text("Duell")'); await mod.click('button:has-text("Face-off")')
        await pl[3].dispatch_event("#buzz","pointerdown"); await tv.wait_for_timeout(150)
        await mod.locator('.mp-list button').nth(0).click(); await mod.locator('.mp-list button').nth(2).click()
        await mod.click('button:has-text("Fehler (")'); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/9duellx.png")
        await tv.wait_for_timeout(1700)
        await mod.locator('button:has-text("Topf an")').nth(1).click(); await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/9duell.png")
        # Panto
        await mod.click('nav button:has-text("Pantomime")'); await mod.click('button:has-text("starten")'); await tv.wait_for_timeout(1200)
        await mod.click('button:has-text("Erraten")'); await tv.wait_for_timeout(300); await tv.screenshot(path="tests/out/10panto.png"); await mod.screenshot(path="tests/out/10mod.png",full_page=True)
        await mod.click('button:has-text("Runde stoppen")')
        # Wer steckt drin? (braucht ein beliebiges Gesichtsfoto unter tests/out/face.jpg)
        await ed.click('[data-t="mix"]'); await ed.click('[data-act="madd"]')
        await ed.set_input_files('[data-mixfile="0"]', "tests/out/face.jpg"); await ed.wait_for_selector('.mixthumb img')
        await ed.fill('[data-p="mix.items.0.a"]','Will Smith'); await ed.fill('[data-p="mix.items.0.b"]','Kiru'); await tv.wait_for_timeout(500)
        await mod.click('nav button:has-text("Wer steckt drin?")'); await mod.click('button:has-text("Bild starten")'); await tv.wait_for_timeout(1500); await tv.screenshot(path="tests/out/11mix.png")
        await pl[0].dispatch_event("#buzz","pointerdown"); await mod.click('button:text-is("Will Smith")'); await mod.click('button:has-text("Werten")')
        await pl[2].wait_for_selector("#buzz:not([disabled])"); await pl[2].dispatch_event("#buzz","pointerdown"); await mod.click('button:text-is("Kiru")'); await mod.click('button:has-text("Werten")')
        await tv.wait_for_timeout(300); await tv.screenshot(path="tests/out/11mix2.png")
        # Finale
        await mod.click('nav button:has-text("Finale")'); await tv.wait_for_timeout(150); await tv.screenshot(path="tests/out/12fin0.png")
        await mod.click('button:has-text("2 Einsätze")'); await pl[0].wait_for_selector("#inp")
        await pl[0].fill("#inp","99999"); await pl[0].click("form button"); await pl[2].fill("#inp","100"); await pl[2].click("form button")
        await mod.click('button:has-text("3 Frage")'); await pl[1].wait_for_selector('#inp[type=text]')
        await pl[1].fill("#inp","Daniel Peter"); await pl[1].click("form button"); await pl[3].fill("#inp","Lindt"); await pl[3].click("form button")
        await mod.click('button:has-text("4 Auflösung")'); await tv.wait_for_timeout(200)
        await mod.locator('.mp-fin').nth(0).locator('button:has-text("Richtig")').click(); await mod.locator('.mp-fin').nth(1).locator('button:has-text("Falsch")').click()
        await tv.wait_for_timeout(200); await tv.screenshot(path="tests/out/12fin.png")
        await mod.click('button:has-text("Sieger zeigen")'); await tv.wait_for_timeout(300); await tv.screenshot(path="tests/out/13sieger.png")
        await pl[0].screenshot(path="tests/out/p0.png"); await mod.screenshot(path="tests/out/m.png")
        # drawer
        await tv.keyboard.press("s"); await tv.wait_for_timeout(300); await tv.screenshot(path="tests/out/14drawer.png")
        print("scores:", await tv.inner_text(".top"))
        await b.close()
    print("ERRORS:", "\n".join(errs) or "none")
asyncio.run(main())
