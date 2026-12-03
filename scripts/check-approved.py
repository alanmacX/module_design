"""Check the approved-only entry, removed routes, and the retained XiaoTie preview links."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import os
from playwright.sync_api import sync_playwright
from album_test_network import install
root=Path(__file__).resolve().parents[1]
retired=['meridian','regulator','wave1-curated','wave2-albums','wave3-curated','wave5-curated']
assert all(not (root/p).exists() for p in retired)
assert not (root/'catalog-v2/runtime/fixtures.js').exists()
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root)) as s:
    Thread(target=s.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{s.server_port}'
    cfg={'args':['--disable-dev-shm-usage','--no-zygote']}
    if os.getenv('BROWSER'):cfg['executable_path']=os.environ['BROWSER']
    with sync_playwright() as p:
        browser=p.chromium.launch(**cfg)
        page=browser.new_page(viewport={'width':390,'height':780},timezone_id='Asia/Shanghai')
        install(page)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(base+'/catalog-v2/')
        ids=lambda:page.locator('#grid article').evaluate_all("(rows)=>rows.map(row=>row.dataset.id)")
        assert ids()==['album-sleeve-stage','album-ink','pet-weather-3d','pet-course-slip']
        assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
        assert not page.request.get(base+'/catalog-v2/album/ambient.js').ok
        page.locator('#aspect').select_option('2')
        assert ids()==['album-sleeve-stage','album-ink','pet-weather-3d','pet-course-slip']
        page.locator('button[data-key=pet]').click()
        assert ids()==['pet-weather-3d','pet-course-slip']
        assert page.get_by_role('link',name='小贴天气 打开预览').count()==1
        page.get_by_role('link',name='小贴天气 打开预览').click()
        page.wait_for_function("document.querySelectorAll('.weather-icon').length===8")
        assert page.evaluate('Promise.all([...document.images].map(i=>i.decode())).then(()=>true)')
        page.goto(base+'/xiaotie-studio/')
        assert page.locator('main nav a').count()==2
        page.get_by_role('link',name='小贴课签 本节压在前面，下一节叠在后面').click()
        assert page.locator('.widget').count()==2
        assert page.locator('.widget[data-phase=class] .rear:visible').count()==2
        for name in retired:assert page.request.get(base+'/'+name+'/').status==404
        assert not errors,errors
        browser.close()
    s.shutdown()
print('PASS four approved entries, old paths removed, and both XiaoTie previews.')
