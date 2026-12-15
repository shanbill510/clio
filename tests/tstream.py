import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
url=URL; errs=[]
def log(*a): print(*a)
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(700)
    pg.click('#tl .row[data-sel="d-emanc"] .ttl'); pg.wait_for_timeout(400)
    log('timeline click -> reader:',pg.inner_text('#drawer h2'),'docked:',pg.evaluate("document.body.classList.contains('docked')"))
    pg.screenshot(path=str(OUT/f's1-timeline.png'))
    pg.click('#drawer [data-dtab="conn"]'); pg.click('#drawer .dbody [data-open]'); pg.wait_for_timeout(300)
    log('follow link ->',pg.inner_text('#drawer h2'),'| trail:',pg.inner_text('#drawer .trail') if pg.query_selector('#drawer .trail') else None)
    pg.click('#drawer [data-rback]'); pg.wait_for_timeout(200); log('back ->',pg.inner_text('#drawer h2'))
    # switch page: reader stays
    pg.click('#nav a[href="#browse"]'); pg.wait_for_timeout(400)
    log('after nav to Browse, reader still:',pg.inner_text('#drawer h2'))
    pg.fill('#bq','douglass'); pg.wait_for_timeout(200); log('browse filter:',pg.inner_text('#bcount'))
    pg.click('[data-bf="people"]'); pg.wait_for_timeout(200); log('people filter:',pg.inner_text('#bcount'))
    pg.fill('#bq',''); pg.click('[data-bf="hist"]'); pg.wait_for_timeout(200); log('historians:',pg.inner_text('#bcount'))
    pg.click('.bopen[data-open="h:h-nolan"]'); pg.wait_for_timeout(200); log('open historian:',pg.inner_text('#drawer h2'))
    pg.screenshot(path=str(OUT/f's2-browse.png'))
    # global search
    pg.fill('#gq','tubman'); pg.wait_for_timeout(300); log('gs options:',len(pg.query_selector_all('#gres .gopt')))
    pg.screenshot(path=str(OUT/f's3-search.png'))
    pg.click('#gres .gopt'); pg.wait_for_timeout(200); log('gs open:',pg.inner_text('#drawer h2'))
    pg.fill('#gq','secession'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400); log('enter -> browse count:',pg.inner_text('#bcount'), location:=pg.evaluate('location.hash'))
    pg.click('#view [data-ghl]'); pg.wait_for_timeout(500); log('highlight on timeline:',pg.inner_text('.selbar'))
    # article page: chips open reader
    pg.goto(url+'#a-causes'); pg.wait_for_timeout(500)
    pg.click('.art .ev'); pg.wait_for_timeout(300); log('article chip -> reader:',pg.inner_text('#drawer h2'))
    pg.screenshot(path=str(OUT/f's4-article.png'))
    # article inside reader
    pg.evaluate("location.hash='#browse/art'"); pg.wait_for_timeout(400)
    pg.click('.bopen'); pg.wait_for_timeout(300); log('article in reader tabs:',pg.inner_text('#drawer .dtabs'))
    pg.click('#drawer .dbody .ev'); pg.wait_for_timeout(200); log('chip inside reader ->',pg.inner_text('#drawer h2'))
    # show on timeline from browse keeps reader
    pg.click('#drawer [data-tl]'); pg.wait_for_timeout(600); log('show on timeline: hash',pg.evaluate('location.hash'),'sel row:',bool(pg.query_selector('#tl .row.sel')),'reader:',bool(pg.query_selector('#drawer')))
    # old links
    pg.goto(url+'#src-d-mosby'); pg.wait_for_timeout(500); log('#src deep link ->',pg.inner_text('#drawer h2'))
    pg.goto(url+'#people'); pg.wait_for_timeout(400); log('#people ->',pg.inner_text('#bcount'))
    # full profile + doc viewer from reader
    pg.click('.bopen[data-open="douglass"]'); pg.click('#drawer [data-full]'); pg.wait_for_timeout(300); log('dossier:',pg.inner_text('#modal h1'))
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); log('esc closes all:',not pg.query_selector('#drawer'))
    # library
    pg.goto(url+'#browse/doc'); pg.wait_for_timeout(300); pg.click('.bopen[data-open="d-emanc"]'); pg.click('#drawer [data-save]'); pg.wait_for_timeout(200)
    pg.click('#nav a[href="#library"]'); pg.wait_for_timeout(400); pg.click('.lit [data-open]'); pg.wait_for_timeout(200); log('library open:',pg.inner_text('#drawer h2'))
    # every item opens in reader with every tab
    keys=pg.evaluate("""()=>{const out=[];document.querySelectorAll('x').forEach(()=>{});return null}""")
    pg.goto(url+'#browse'); pg.wait_for_timeout(400)
    ids=pg.eval_on_selector_all('.bopen','e=>e.map(x=>x.dataset.open)')
    bad=[]
    for k in ids:
        pg.click(f'.bopen[data-open="{k}"]')
        for t in pg.eval_on_selector_all('#drawer [data-dtab]','e=>e.map(x=>x.dataset.dtab)'):
            pg.click(f'#drawer [data-dtab="{t}"]')
        if pg.inner_text('#drawer h2').strip()=='' : bad.append(k)
    log('all items in reader:',len(ids),'bad',bad)
    pg.close()
    # phone
    pg=b.new_page(viewport={'width':390,'height':820}); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(600); pg.screenshot(path=str(OUT/f's5-phone-top.png'))
    pg.click('#tl .row[data-sel="d-emanc"] .ttl'); pg.wait_for_timeout(300); pg.screenshot(path=str(OUT/f's6-phone-reader.png'))
    pg.click('#drawer [data-tl]'); pg.wait_for_timeout(400); log('phone show-on-timeline closes reader:',not pg.query_selector('#drawer'))
    pg.goto(url+'#browse'); pg.wait_for_timeout(400); pg.screenshot(path=str(OUT/f's7-phone-browse.png'))
    b.close()
print('errors',errs)
