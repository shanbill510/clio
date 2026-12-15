import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
url=URL; errs=[]
FAKE="""
window.claude={use:async(n)=>{ if(n==='sample'){const f=async()=>({text:''});f.json=async(prompt)=>({suggestions:[
 {type:'addition',target:'tubman',text:'Tubman later received a pension for her wartime service as a nurse.',quote:'In 1899 Congress granted Harriet Tubman a pension of twenty dollars a month for her service as a nurse',reason:'New fact.'},
 {type:'cite',key:'tubman:2',quote:'she served the Union army in South Carolina as a nurse, scout and spy during the war',reason:'Supports paragraph.'},
 {type:'link',from:'tubman',to:'barton',label:'worked alongside',quote:'this sentence is not in the passage at all and should be dropped',reason:'x'}
]});f.limits=async()=>({});return f} return null }};
"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':1440,'height':900}); ctx.add_init_script(FAKE); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url+'#sources'); pg.wait_for_timeout(11000)
    print(pg.inner_text('.edsum').replace('\n',' '))
    pg.fill('#srcf [name=title]','Test biography of Tubman'); pg.fill('#srcf [name=by]','A. Writer'); pg.fill('#srcf [name=year]','2004')
    pg.fill('#srcf [name=text]','Born in Maryland, she served the Union army in South Carolina as a nurse, scout and spy during the war. In 1899 Congress granted Harriet Tubman a pension of twenty dollars a month for her service as a nurse, after years of petitions.')
    pg.click('#srcf .edgo'); pg.wait_for_timeout(1500)
    print('msg:',pg.inner_text('#srcmsg'))
    print('props:',len(pg.query_selector_all('.prop[data-prop]')))
    pg.screenshot(path=str(OUT/f'src1.png'))
    for _ in range(2):
        pg.click('[data-papprove]'); pg.wait_for_timeout(500)
    print('msg:',pg.inner_text('#srcmsg'),'| left:',len(pg.query_selector_all('.prop[data-prop]')))
    pg.click('.bopen, [data-open="tubman"]') if False else None
    pg.goto(url+'#browse/people'); pg.wait_for_timeout(500); pg.click('.bopen[data-open="tubman"]'); pg.wait_for_timeout(300)
    t=pg.inner_text('#drawer .dbody'); print('reader has addition:', 'pension for her wartime' in t, '| fn count:',len(pg.query_selector_all('#drawer sup.fn')),'| cn:',len(pg.query_selector_all('#drawer sup.cn')))
    pg.click('#drawer sup.fn a'); pg.wait_for_timeout(400)
    pg.screenshot(path=str(OUT/f'src2.png'))
    pg.click('#drawer [data-full]'); pg.wait_for_timeout(300); print('dossier fns:',len(pg.query_selector_all('#modal sup.fn')))
    pg.keyboard.press('Escape')
    pg.goto(url+'#sources'); pg.wait_for_timeout(500); pg.click('[data-sf="ed"]'); print('editor sources:',pg.inner_text('#scount'), '| uses:',pg.inner_text('#slist .suses summary'))
    b.close()
print('errors',errs)
