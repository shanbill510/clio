import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1440,'height':900},permissions=['clipboard-read','clipboard-write'])
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    bad=[];pg.on('response',lambda r:bad.append(r.url) if r.status>=400 else None)
    pg.add_init_script("localStorage.setItem('clio-prefs',JSON.stringify({tourSeen:true}))")
    # pretend repo is set
    pg.route('**/index.html',lambda route:route.fulfill(body=open(pathlib.Path(__file__).parent.parent/'index.html').read().replace('<meta name="clio-repo" content="">','<meta name="clio-repo" content="someone/clio">'),content_type='text/html'))
    pg.goto(URL);pg.wait_for_timeout(2500)
    pg.evaluate("openReader('lincoln')");pg.wait_for_timeout(600)
    img=pg.locator('#drawer img').first
    print('lincoln portrait:',img.get_attribute('src') if img.count() else None, 'loaded:',pg.evaluate("[...document.querySelectorAll('#drawer img')].every(i=>i.complete&&i.naturalWidth>0)"))
    print('report link:',pg.locator('#drawer a:has-text("Report a problem")').get_attribute('href')[:90])
    pg.evaluate("openReader('sumter')");pg.wait_for_timeout(400)
    print('sumter inline additions:',pg.locator('#drawer .addn').count())
    print('glass negatives item:',pg.evaluate("location.hash='#browse'")or pg.locator('text=Civil War glass negatives of Brady and Gardner').count())
    pg.evaluate("location.hash='#editor'");pg.wait_for_timeout(500)
    print('editor note:',pg.locator('.pubnote').inner_text()[:160])
    pg.evaluate("location.hash='#sources'");pg.wait_for_timeout(500)
    pg.fill('#srcf [name=title]','Test source')
    print('src issue btn:',pg.locator('[data-srcissue]').count())
    pg.click('#askbtn');pg.wait_for_timeout(300)
    print('ask buttons:',pg.locator('#askf button').all_inner_texts(),'|',pg.inner_text('.askfoot')[:80])
    pg.fill('#askq','Why did Lee invade Pennsylvania?');pg.keyboard.press('Enter') if False else pg.click('#askf [data-aicopy]');pg.wait_for_timeout(300)
    print('clipboard starts:',pg.evaluate('navigator.clipboard.readText()')[:120].replace('\n',' '))
    pg.screenshot(path=str(OUT/'static-ask.png'))
print('404s:',[u for u in bad if 'fonts' not in u][:5]);print('errors',errs)
