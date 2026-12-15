import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
url=''+URL+'#editor'; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for vp in [(1440,900),(390,820)]:
        pg=b.new_page(viewport={'width':vp[0],'height':vp[1]}); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(600)
        pg.click('#edf-portrait [name=who]'); print(vp[0],'open on focus:',len(pg.query_selector_all('#pl-who [data-pk]')))
        pg.type('#edf-portrait [name=who]','doug'); pg.wait_for_timeout(100)
        print(' filtered:',pg.inner_text('#pl-who'))
        pg.screenshot(path=str(OUT/f'p-{vp[0]}.png'))
        pg.click('#pl-who [data-pk]'); print(' chosen:',pg.input_value('#edf-portrait [name=who]'))
        # keyboard on connect
        pg.click('[data-edtab=link]'); pg.click('#edf-link [name=from]'); pg.type('#edf-link [name=from]','lincoln'); pg.keyboard.press('Enter')
        print(' from (keyboard):',pg.input_value('#edf-link [name=from]'))
        pg.type('#edf-link [name=label]','wro'); pg.click('#pl-label [data-pk]'); print(' label:',pg.input_value('#edf-link [name=label]'))
        pg.type('#edf-link [name=to]','gettysburg add'); pg.click('#pl-to [data-pk]'); print(' to:',pg.input_value('#edf-link [name=to]'),'| sentence:',pg.inner_text('#edlpv'))
        pg.close()
    b.close()
print('errors',errs)
