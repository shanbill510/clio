import os, pathlib
URL=os.environ.get('CLIO_URL','http://localhost:8000/index.html')
OUT=pathlib.Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
url=URL; errs=[]
FAKE="""window.claude={use:async(n)=>{if(n==='sample'){const f=async(input,o)=>{const t='Good question. Lincoln first framed the war as saving the Union [[d-greeley]], then made emancipation a war aim [[d-emanc]]. What changed between the two? [[nope]]';if(o&&o.onText)o.onText({text:t.slice(0,40)});return {text:t}};f.json=async()=>({});return f}return null}};"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':1440,'height':900}); ctx.add_init_script(FAKE); pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(1800)
    print('banner:',bool(pg.query_selector('#tourban')))
    pg.click('#tourban [data-tour]'); pg.wait_for_timeout(300)
    for i in range(12):
        if not pg.query_selector('#tour'): break
        h=pg.inner_text('#tourh'); pg.screenshot(path=str(OUT/f'tour{i}.png')); print(' step',i+1,h)
        pg.click('[data-tnext]'); pg.wait_for_timeout(700)
    print('tour closed:',not pg.query_selector('#tour'),'banner gone:',not pg.query_selector('#tourban'))
    pg.click('#setbtn'); pg.wait_for_timeout(400)
    for th in ['dark','paper','contrast']:
        pg.check(f'input[name=theme][value={th}]'); pg.wait_for_timeout(150); pg.screenshot(path=str(OUT/f'th-{th}.png'))
    pg.check('input[name=font][value=readable]'); pg.check('input[name=size][value="125"]'); pg.check('input[name=spacing][value=loose]')
    pg.wait_for_timeout(200); pg.screenshot(path=str(OUT/f'set1.png'))
    print('prefs:',pg.evaluate("localStorage.getItem('clio-prefs')"))
    pg.click('[data-resetprefs]'); pg.wait_for_timeout(200)
    # Ask Clio
    pg.goto(url+'#browse/people'); pg.wait_for_timeout(400); pg.click('.bopen[data-open="lincoln"]'); pg.wait_for_timeout(200)
    pg.click('#askbtn'); pg.wait_for_timeout(200)
    print('ask tabs:',pg.inner_text('#askp .dtabs').replace('\n',' | '))
    pg.click('[data-aiq]'); pg.wait_for_timeout(500)
    print('answer:',pg.inner_text('#askbody')[-260:].replace('\n',' | '),'| chips:',len(pg.query_selector_all('#askbody .aichip')))
    pg.fill('#askq','Why did he wait?'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    print('msgs shown:',len(pg.query_selector_all('#askbody .aimsg')))
    pg.screenshot(path=str(OUT/f'ask1.png'))
    pg.click('[data-aimode=claim]'); pg.fill('#askq','The war was about states rights'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    pg.click('[data-aimode=quiz]'); pg.click('[data-aistart]'); pg.wait_for_timeout(500); print('quiz msgs:',len(pg.query_selector_all('#askbody .aimsg')))
    pg.click('#askbody .aichip'); pg.wait_for_timeout(300); print('chip opens:',pg.inner_text('#drawer h2'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); print('ask closed:',not pg.query_selector('#askp'))
    pg.close()
    pg=ctx.new_page(); pg.set_viewport_size({'width':390,'height':820}); pg.goto(url+'#settings'); pg.wait_for_timeout(500); pg.screenshot(path=str(OUT/f'set-phone.png'),full_page=False)
    pg.click('#askbtn'); pg.wait_for_timeout(200); pg.screenshot(path=str(OUT/f'ask-phone.png'))
    b.close()
print('errors',errs)
