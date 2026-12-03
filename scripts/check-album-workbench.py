"""Chromium acceptance checks for the rebuilt album workbench."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import os
from playwright.sync_api import sync_playwright
from album_test_network import install

repo=Path(__file__).resolve().parents[1]
out=Path(os.getenv('EDITORIAL_OUTPUT',repo/'.build'));out.mkdir(exist_ok=True,parents=True)
assert not (repo/'wave2-albums').exists()
with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=repo)) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/catalog-v2/'
    with sync_playwright() as p:
        cfg={'args':['--disable-dev-shm-usage','--no-zygote']}
        if os.getenv('BROWSER'): cfg['executable_path']=os.environ['BROWSER']
        b=p.chromium.launch(**cfg)
        errors=[]
        for width in (320,390,790):
            page=b.new_page(viewport={'width':width,'height':660},device_scale_factor=2)
            install(page)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(base+'album/?sheet=1')
            page.locator('.record-card[data-art-ready]').last.wait_for()
            page.evaluate('document.fonts.ready')
            assert page.locator('.record-card[data-art-ready]').count()==8
            assert page.evaluate("new Set([...document.querySelectorAll('.record-card')].map(card=>card.style.getPropertyValue('--light'))).size===4")
            assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
            assert page.evaluate("""[...document.querySelectorAll('.record-card')].every(c=>{
              const a=c.querySelector('.record-sleeve').getBoundingClientRect();
              const t=c.querySelector('.record-copy').getBoundingClientRect();
              return c.dataset.shape==='wide'?a.left>=t.right-1:a.bottom<=t.top+2;
            })"""), 'sleeve intersects metadata'
            if width==790:page.screenshot(path=str(out/'FridgeMemo-唱片封套.png'),full_page=True)
            page.close()
        page=b.new_page(viewport={'width':1000,'height':750})
        install(page)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(base+'?group=album')
        assert page.locator('#grid article').count()==3
        page.locator('#grid .record-card[data-art-ready]').wait_for()
        page.locator('#aspect').select_option('2')
        page.locator('#size').select_option('180')
        page.locator('#mode').select_option('long')
        assert page.locator('.record-card[data-long][data-shape=wide]').count()==1
        page.locator('#mode').select_option('empty')
        assert page.get_by_text('未添加封面',exact=True).count()==2
        page.locator('[data-key=all]').click()
        assert page.locator('#grid article').count()==4
        assert page.locator('#grid article[data-id^="album-"]').count()==2
        page.locator('[data-key=pet]').click()
        assert page.locator('#grid article').count()==2
        page.goto(base+'album/')
        page.locator('summary').click()
        from io import BytesIO
        from PIL import Image
        image=BytesIO();Image.new('RGB',(240,240),(205,225,212)).save(image,format='PNG')
        page.locator('input[name=cover]').set_input_files({'name':'local.png','mimeType':'image/png','buffer':image.getvalue()})
        page.locator('input[name=title]').fill('很长很长的专辑名字用来检查小组件不会覆盖封套')
        page.locator('input[name=artist]').fill('王菲')
        page.get_by_role('button',name='预览').click()
        page.locator('.record-card[data-long][data-art-ready]').last.wait_for()
        assert page.locator('.record-card[data-long]').count()==2
        page.locator('input[name=cover]').set_input_files({'name':'bad.jpg','mimeType':'image/jpeg','buffer':b'not a picture'})
        page.get_by_role('button',name='预览').click()
        page.get_by_text('读取失败，原预览未改动。').wait_for()
        assert page.locator('.record-row').count()==5
        assert not errors,errors
        b.close()
    server.shutdown()
print('PASS: 8 real album renders, 320/390/790px, integrated two-album tab, approved-only catalog, pet subset, extremes and local import.')
