"""Exercise the square-only, unfiltered cover and its dynamic border."""
from io import BytesIO
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import os
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from album_test_network import install
repo=Path(__file__).resolve().parents[1]
out=Path(os.getenv('EDITORIAL_OUTPUT',repo/'.build'));out.mkdir(exist_ok=True,parents=True)
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=repo)) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/catalog-v2/'
    with sync_playwright() as p:
        launch={'args':['--disable-dev-shm-usage','--no-zygote']}
        if os.getenv('BROWSER'):launch['executable_path']=os.environ['BROWSER']
        b=p.chromium.launch(**launch)
        errors=[]
        for width in (320,390,706):
            page=b.new_page(viewport={'width':width,'height':700},device_scale_factor=2)
            install(page)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(base+'album/?design=ambient&sheet=1')
            page.wait_for_function("document.querySelectorAll('.ambient-card[data-ambient-ready]').length===4")
            assert page.locator('body').inner_text().strip()==''
            assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
            assert page.evaluate("""() => [...document.querySelectorAll('.ambient-card')].every(e=>{
                  const im=e.querySelector('img'),s=getComputedStyle(im),r=e.getBoundingClientRect();
                  return s.objectFit==='contain'&&s.filter==='none'&&s.mixBlendMode==='normal'&&
                    s.opacity==='1'&&im.src.startsWith('https://is1-ssl.mzstatic.com/')&&Math.abs(r.width-r.height)<1&&
                    e.textContent===''&&e.dataset.shape==='square';
               })""")
            assert page.evaluate("""() => new Set([...document.querySelectorAll('.ambient-card canvas')].map(
               c=>[...c.getContext('2d').getImageData(6,128,1,1).data].join(',')
               )).size===4""")
            if width==706:
                page.screenshot(path=str(out/'FridgeMemo-纯封面.png'),full_page=True)
            page.close()
        page=b.new_page(viewport={'width':390,'height':780})
        install(page)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(base+'album/?design=ambient');page.locator('summary').click()
        canvas=Image.new('RGB',(360,240),(0,0,0));brush=ImageDraw.Draw(canvas)
        brush.rectangle((0,0,179,239), fill=(228,28,39))
        brush.rectangle((180,0,359,239), fill=(25,49,219))
        blob=BytesIO();canvas.save(blob,format='PNG')
        page.locator('input[name=cover]').set_input_files({'name':'border.png','mimeType':'image/png','buffer':blob.getvalue()})
        page.get_by_role('button', name='预览').click()
        page.wait_for_function("document.querySelectorAll('.ambient-card[data-ambient-ready]').length===5")
        assert page.evaluate("""() => {
               const e=document.querySelector('.ambient-card'),img=e.querySelector('img'),r=img.getBoundingClientRect();
               const c=e.querySelector('canvas').getContext('2d');
               const [lr,lg,lb]=c.getImageData(8,128,1,1).data;
               const [rr,rg,rb]=c.getImageData(247,128,1,1).data;
               return Math.abs(r.width/r.height-1.5)<.015 && lr>lb*2 && rb>rr*2 && img.src.startsWith('blob:');
            }""")
        page.locator('#album-design').select_option('ink')
        page.wait_for_function("document.querySelectorAll('.ink-card[data-art-ready]').length===10")
        page.locator('#album-design').select_option('ambient')
        page.wait_for_function("document.querySelectorAll('.ambient-card[data-ambient-ready]').length===5")
        page.goto(base+'?group=album')
        assert page.locator('#grid article').count()==3
        assert page.locator('.ambient-card').count()==1
        page.locator('#aspect').select_option('2')
        assert page.locator('#grid article').count()==2
        assert page.locator('.ambient-card').count()==0
        assert page.locator('[data-key=album]').inner_text()=='音乐专辑 (2)'
        page.locator('#aspect').select_option('1')
        assert page.locator('[data-key=album]').inner_text()=='音乐专辑 (3)'
        assert page.locator('.ambient-card').count()==1
        page.locator('#mode').select_option('empty')
        assert page.locator('.ambient-card[data-empty]').inner_text()==''
        assert not errors,errors
        b.close()
    server.shutdown()
print('PASS square-only routes, zero visible text, unmodified source image, four distinct frames and rectangular import.')
