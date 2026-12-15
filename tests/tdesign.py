import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
import json
from playwright.sync_api import sync_playwright
U=URL
edits=[{"_id":"ref-r-ed-test","kind":"ref","id":"r-ed-test","ref":{"t":"web","title":"Fort Sumter test source","by":"ABT","site":"battlefields.org","year":"","url":"https://www.battlefields.org/x","excerpt":"Fort Sumter, Charleston Harbor, April 12-14, 1861. Confederate guns opened fire at about 4:30 a.m. on April 12."}},
       {"_id":"add-1","kind":"addition","target":"sumter","text":"Confederate guns opened fire at about 4:30 a.m. on 12 April.","refs":["r-ed-test"],"quote":"x"}]
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in (800,1440):
        pg=b.new_page(viewport={'width':w,'height':900})
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script("localStorage.setItem('clio-edits',%s);localStorage.setItem('clio-prefs',JSON.stringify({tourSeen:true}))"%json.dumps(json.dumps(edits)))
        pg.goto(U);pg.wait_for_timeout(2500)
        print(w,'menu btn visible',pg.is_visible('#menubtn'),'nav visible',pg.is_visible('#nav'))
        if w==800:
            pg.click('#menubtn');print(' after click nav visible',pg.is_visible('#nav'))
            pg.click('#nav a[href="#editor"]');pg.wait_for_timeout(300);print(' nav closed after nav',not pg.is_visible('#nav'),pg.evaluate('location.hash'))
            pg.screenshot(path=str(OUT/f'd-800.png'))
            pg.goto(U);pg.wait_for_timeout(1500)
        chips=pg.locator('.tg').first.locator('.chip').count();print(' person chips shown',chips)
        pg.click('[data-tgmore="per"]');print(' after All:',pg.locator('.tg').first.locator('.chip').count())
        pg.hover('.od >> nth=3',force=True);print(' caption:',pg.inner_text('#ovcap'))
        ab=pg.locator('#askbtn').bounding_box();print(' ask left x',ab and ab['x'])
        pg.screenshot(path=str(OUT/f'd-home-{w}.png'))
        pg.evaluate("openReader('sumter')");pg.wait_for_timeout(500)
        print(' addn inline:',pg.locator('#drawer p .addn').count(),'From the sources heading:',pg.locator('#drawer h3:has-text("From the sources")').count())
        print(' cn tag text:',pg.locator('#drawer sup.cn').first.inner_text())
        pg.screenshot(path=str(OUT/f'd-reader-{w}.png'))
        pg.evaluate("location.hash='#editor'");pg.wait_for_timeout(400)
        msgs=pg.evaluate("checkData().filter(x=>/approved source/.test(x.msg)).map(x=>x.msg)");print(' date clash:',msgs)
        pg.evaluate("location.hash='#sources'");pg.wait_for_timeout(400)
        print(' source type default:',pg.eval_on_selector('#srcf select[name=t]','e=>e.value'))
        pg.select_option('#srcf select[name=t]','doc');pg.evaluate("location.hash='#browse'");pg.wait_for_timeout(200);pg.evaluate("location.hash='#sources'");pg.wait_for_timeout(300)
        print(' remembered:',pg.eval_on_selector('#srcf select[name=t]','e=>e.value'))
        pg.evaluate("localStorage.removeItem('clio-srctype')")
        # suggestion fold
        pg.evaluate("location.hash='#editor'");pg.wait_for_timeout(300)
        pg.evaluate("startSuggest('ed-x',{id:'ed-x',t:'doc',n:'Test camp photographs',d:'1863',s:'Photographs of camps and ruins.',au:'Unknown',repo:'LoC'},{year:1863.5})");pg.click('[data-edtab="link"]');pg.wait_for_timeout(400)
        print(' weak fold:',pg.locator('details.sgweak').count(),pg.locator('details.sgweak summary').all_inner_texts())
        pg.screenshot(path=str(OUT/f'd-sug-{w}.png'),full_page=False)
        pg.close()
print('errors',errs)
