import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
url=URL; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':1440,'height':900}); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url+'#a-emanc'); pg.wait_for_timeout(500)
    print('button:',pg.inner_text('[data-jumpstudy]'))
    pg.click('[data-jumpstudy]'); pg.wait_for_timeout(500)
    pg.fill('#view [data-gf="a-emanc"]','Lincoln moved from saving the Union to ending slavery as a way to save it.')
    pg.click('#view [data-gadd="a-emanc"][data-list="terms"]'); pg.keyboard.type('War measure')
    pg.fill('#view [data-gt="a-emanc"][data-i="0"][data-k="d"]','A step justified by war powers.')
    pg.check('#view [data-gev="a-emanc"][data-id="d-greeley"]'); pg.wait_for_timeout(100)
    pg.fill('#view [data-gw="a-emanc"][data-id="d-greeley"]','Shows his first aim was the Union.')
    pg.click('#view [data-gadd="a-emanc"][data-list="questions"]'); pg.keyboard.type('Did the border states object?')
    pg.wait_for_timeout(1200); print('status:',pg.inner_text('#view [data-gstat="a-emanc"]'))
    pg.screenshot(path=str(OUT/f'g1.png'))
    # reader mirror
    pg.click('#view .gev [data-open="d-greeley"]'); pg.wait_for_timeout(200)
    pg.click('#drawer [data-rback]') if pg.query_selector('#drawer [data-rback]:not([disabled])') else None
    pg.goto(url+'#browse/art'); pg.wait_for_timeout(400); pg.click('.bopen[data-open="a-emanc"]'); pg.click('#drawer [data-dtab=guide]'); pg.wait_for_timeout(200)
    print('reader summary:',pg.input_value('#drawer [data-gf="a-emanc"]')[:40],'| term:',pg.input_value('#drawer [data-gt="a-emanc"][data-i="0"][data-k="t"]'))
    pg.screenshot(path=str(OUT/f'g2.png'))
    # persistence
    pg.reload(); pg.wait_for_timeout(600); pg.goto(url+'#library'); pg.wait_for_timeout(500)
    print('library:',pg.inner_text('#view').split('My study guides')[1][:200].replace('\n',' | '))
    pg.click('#view [data-jumpguide]'); pg.wait_for_timeout(600); print('jump focus:',pg.evaluate("document.activeElement.id"))
    # remove term
    pg.click('#view [data-gdel="a-emanc"][data-list="terms"]'); pg.wait_for_timeout(900); print('terms left:',len(pg.query_selector_all('#view .gterm')))
    pg.set_viewport_size({'width':390,'height':820}); pg.wait_for_timeout(300); pg.screenshot(path=str(OUT/f'g3.png'))
    b.close()
print('errors',errs)
