import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1440,'height':900})
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/index.html',lambda route:route.fulfill(body=open(pathlib.Path(__file__).parent.parent/'index.html').read().replace('<meta name="clio-repo" content="">','<meta name="clio-repo" content="someone/clio">'),content_type='text/html'))
    for h in ['#src-lincoln','#src-chattanooga','#a-course','#teach','']:
        pg.goto(URL+h);pg.wait_for_timeout(1500)
        print(h or 'home', pg.locator('#drawer h2').all_inner_texts()[:1], pg.locator('#drawer a:has-text("Report a problem")').count())
print('errors',errs)
