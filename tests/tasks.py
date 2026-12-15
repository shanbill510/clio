import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
U=URL
errs=[];log=[]
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1440,'height':900},permissions=['clipboard-read','clipboard-write'])
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('clio-prefs',JSON.stringify({tourSeen:true}))")
    pg.goto(U);pg.wait_for_timeout(1500)
    # TASK 1: research the course of the war
    pg.fill('#gq','course of the war');pg.wait_for_timeout(400)
    log.append('search: '+pg.inner_text('#gres')[:200].replace('\n',' | '))
    pg.click('#gres >> text=The course of the war, 1861–1865');pg.wait_for_timeout(500)
    art=pg.inner_text('#drawer');log.append('ARTICLE:\n'+art[:4000])
    pg.click('#drawer >> text=Save to My Library');pg.wait_for_timeout(200)
    for ev in ['Battle of Chancellorsville','Fall of Petersburg and Richmond','Johnston surrenders at Bennett Place']:
        pg.click(f'#drawer >> text="{ev}"');pg.wait_for_timeout(400)
        log.append('EVENT '+ev+':\n'+pg.inner_text('#drawer .dbody')[:1500])
        pg.click('#drawer >> text=Save to My Library') if pg.locator('#drawer >> text=Save to My Library').count() else None
        pg.click('#drawer .dnav button >> nth=0');pg.wait_for_timeout(300)
    pg.click('#drawer [data-cite]');pg.wait_for_timeout(300);log.append('CITE:\n'+pg.inner_text('#csheet')[:900]);pg.screenshot(path=str(OUT/f'cite.png'));pg.click('[data-cclose]')
    pg.click('#nav a[href="#library"]');pg.wait_for_timeout(500)
    pg.click('[data-bib]');pg.wait_for_timeout(300);log.append('BIB:\n'+pg.input_value('.bibta')[:2500]);pg.screenshot(path=str(OUT/f'bib.png'));pg.click('[data-cclose]')
    # TASK 2: presentation on 1863 from saved items
    for id_ in ['gettysburg','vicksburg','chattanooga','emanc','wagner']:
        pg.evaluate(f"openReader('{id_}')");pg.wait_for_timeout(250)
        if pg.locator('#drawer >> text=Save to My Library').count():pg.click('#drawer >> text=Save to My Library')
    pg.click('#nav a[href="#library"]');pg.wait_for_timeout(500)
    pg.click('[data-present="library"]');pg.wait_for_timeout(500)
    n=pg.inner_text('.pbar span');log.append('library deck: '+n)
    for i in range(3):pg.screenshot(path=str(OUT/f'lib-slide{i}.png'));pg.keyboard.press('ArrowRight');pg.wait_for_timeout(200)
    pg.keyboard.press('Escape');pg.wait_for_timeout(200)
    # TASK 3: teach
    pg.click('#nav a[href="#teach"]');pg.wait_for_timeout(500)
    log.append('TEACH:\n'+pg.inner_text('#view')[:1800]);pg.screenshot(path=str(OUT/f'teach.png'))
    pg.click('#lesson-a-course [data-share]');pg.wait_for_timeout(300)
    log.append('clipboard: '+pg.evaluate('navigator.clipboard.readText()'))
    pg.click('#lesson-a-course [data-present]');pg.wait_for_timeout(500)
    log.append('lesson deck: '+pg.inner_text('.pbar span'))
    for i in range(4):pg.screenshot(path=str(OUT/f'lesson{i}.png'));pg.keyboard.press('ArrowRight');pg.wait_for_timeout(200)
    pg.keyboard.press('Escape')
    # maps link
    pg.evaluate("openReader('chancellorsville')");pg.wait_for_timeout(300)
    log.append('maplink: '+str(pg.locator('#drawer .maplink a').get_attribute('href')))
    # data check
    pg.evaluate("location.hash='#editor'");pg.wait_for_timeout(300)
    log.append('errors in data: '+str(pg.evaluate("checkData().filter(x=>x.lvl==='error').map(x=>x.msg)")))
print('\n'.join(log));print('errors',errs)
