"""Verify cover-derived colors and capture the album design sheet."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from io import BytesIO
import os
from PIL import Image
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
        for width in (320,390,790):
            page=b.new_page(viewport={'width':width,'height':650},device_scale_factor=2)
            install(page)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(base+'album/?design=ink&sheet')
            page.wait_for_function("document.querySelectorAll('.ink-card[data-art-ready]').length===8")
            page.evaluate('document.fonts.ready')
            assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
            assert page.evaluate("""() => {
                const parse=s=>s.match(/\\d+/g).map(Number);
                const cards=[...document.querySelectorAll('.ink-card')];
                const circles=cards.map(e=>getComputedStyle(e).getPropertyValue('--field'));
                return new Set(circles).size===4 && cards.every((c,i)=>{
                    if(circles[i]!==circles[i^1])return false;
                    const cs=getComputedStyle(c);
                    const bg=parse(cs.backgroundColor);
                    if(![...c.querySelectorAll('.ink-copy p')].every(t=>FridgeInk.contrast(parse(getComputedStyle(t).color),bg)>=4.5))return false;
                    const art=c.querySelector('.ink-art'), t=c.querySelector('.ink-copy').getBoundingClientRect(), card=c.getBoundingClientRect();
                    const raw=getComputedStyle(art), r=art.getBoundingClientRect();
                    if(!art.naturalWidth || raw.objectFit!=='contain' || raw.filter!=='none' || raw.mixBlendMode!=='normal')return false;
                    if(!art.src.startsWith('https://is1-ssl.mzstatic.com/') || c.querySelector('canvas') || /[.…]{2,}/.test(c.querySelector('.ink-title').innerText))return false;
                    return t.left>=card.left-1 && t.right<=card.right+1 && t.top>=card.top-1 && t.bottom<=card.bottom+1 && (c.dataset.shape==='wide'?r.right<=t.left+1:r.bottom<=t.top+3);
                });
            }""")
            if width==790:
                page.screenshot(path=str(out/'FridgeMemo-专辑对开.png'),full_page=True)
            page.close()
        page=b.new_page(viewport={'width':390,'height':750})
        install(page)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(base+'album/')
        page.locator('#album-design').select_option('ink')
        page.locator('summary').click()
        data=BytesIO()
        pic=Image.new('RGB',(256,256),(214,17,89));pic.paste((21,136,183),(128,0,256,256));pic.save(data,format='PNG')
        page.locator('input[name=cover]').set_input_files({'name':'test.png','mimeType':'image/png','buffer':data.getvalue()})
        page.locator('input[name=title]').fill('这是一个特别长的中文专辑名用于检查两行文字不会覆盖封面')
        page.locator('input[name=artist]').fill('一位音乐人')
        page.get_by_role('button',name='预览').click()
        page.locator('.ink-card[data-long][data-art-ready]').last.wait_for()
        assert page.locator('.ink-card[data-long][data-art-ready]').count()==2
        page.locator('#album-design').select_option('sleeve')
        assert page.locator('.record-row').count()==5
        page.locator('#album-design').select_option('ink')
        page.locator('.ink-card[data-long][data-art-ready]').last.wait_for()
        page.goto(base+'?group=album')
        assert page.locator('#grid article').count()==3
        for size in ('180','320'):
            page.locator('#size').select_option(size)
            for aspect in ('1','2'):
                page.locator('#aspect').select_option(aspect)
                page.locator('#mode').select_option('long')
                page.locator('.ink-card[data-long][data-art-ready]').wait_for()
                assert page.evaluate("""() => {
                  const c=document.querySelector('.ink-card'), a=c.getBoundingClientRect(),t=c.querySelector('.ink-copy').getBoundingClientRect();
                  return t.left>=a.left-1&&t.right<=a.right+1&&t.top>=a.top-1&&t.bottom<=a.bottom+1;
                }""")
        page.locator('#mode').select_option('empty')
        assert page.locator('.ink-card[data-empty]').count()==1
        assert page.evaluate("""() => {
          const fill=(r,g,b,a)=>[r,g,b,a,r,g,b,a,r,g,b,a];
          const grey=FridgeInk.colors(fill(80,80,80,255));
          const neutral=x=>Math.max(...x)-Math.min(...x)<=1;
          return neutral(grey.field) && neutral(grey.stock) && FridgeInk.colors(fill(2,3,8,0))===null;
        }""")
        assert not errors,errors
        b.close()
    server.shutdown()
print('PASS 8 original-image renders, no filters or recolored media, distinct palettes, 4.5:1 text, 320/390/790 board, 180/320 widgets, local import, empty and grayscale.')
