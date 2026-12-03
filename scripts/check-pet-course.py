"""Check that the two course slips follow the actual class schedule."""
import os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=Path(os.getenv('EDITORIAL_OUTPUT',root/'.build'));out.mkdir(exist_ok=True,parents=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root)) as s:
    Thread(target=s.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{s.server_port}/xiaotie-studio/course/'
    opts={'args':['--disable-dev-shm-usage','--no-zygote']}
    if os.getenv('BROWSER'):opts['executable_path']=os.environ['BROWSER']
    with sync_playwright() as p:
        browser=p.chromium.launch(**opts)
        for width in [320,390,765]:
            page=browser.new_page(viewport={'width':width,'height':650},device_scale_factor=2,timezone_id='Asia/Shanghai')
            errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
            page.goto(base+'?sheet=1')
            page.locator('#specimens[aria-busy=false]').wait_for()
            page.evaluate('Promise.all(Array.from(document.images,i=>i.decode()))')
            assert page.locator('.widget').count()==6
            assert page.locator('.widget[data-phase=class] .course-name').all_text_contents()==['操作系统原理']*2
            assert page.locator('.widget[data-phase=class] .rear-name').all_text_contents()==['数据库原理']*2
            assert page.locator('.widget[data-phase=next] .course-name').all_text_contents()==['数据库原理']*2
            assert page.locator('.widget[data-phase=off] .course-name').all_text_contents()==['计算机网络']*2
            assert page.locator('.widget [role=progressbar], .widget .range-track, .widget .room-scene').count()==0
            assert page.locator('.widget[data-phase=class] .room-no').all_text_contents()==['A302']*2
            assert page.locator('.widget[data-phase=next] .room-no').all_text_contents()==['B108']*2
            assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
            assert page.evaluate("""() => [...document.querySelectorAll('.widget')].every(w=>{
              const bounds=w.getBoundingClientRect(), print=w.querySelector('.front-print').getBoundingClientRect();
              const pet=w.querySelector('.pet').getBoundingClientRect();
              const name=w.querySelector('.course-name').getBoundingClientRect(), time=w.querySelector('.timing').getBoundingClientRect();
              const next=w.querySelector('.rear-print').getBoundingClientRect();
              return pet.left>=bounds.left-1 && pet.right<=bounds.right+1 &&
                name.top>=print.top-2 && time.bottom<=print.bottom+2 &&
                (w.dataset.next==='false'||(next.bottom<=bounds.bottom+1 && next.top>=w.querySelector('.front').getBoundingClientRect().bottom-2));
            })""")
            assert not errs,errs
            if width==765:page.screenshot(path=str(out/'FridgeMemo-小贴课签.png'),full_page=True)
            page.close()
        page=browser.new_page(viewport={'width':390,'height':850},timezone_id='Asia/Shanghai',reduced_motion='reduce')
        page.goto(base)
        page.get_by_role('button',name='课间').click()
        assert page.locator('.widget[data-phase=next] .course-name').all_text_contents()==['数据库原理']*2
        assert not page.locator('.rear').first.is_visible()
        page.locator('#clock').evaluate("(e)=>{e.value=960;e.dispatchEvent(new Event('input',{bubbles:true}));}")
        assert page.locator('.widget[data-phase=class] .course-name').all_text_contents()==['数据库原理']*2
        page.get_by_role('button',name='放学后').click()
        assert page.locator('.widget[data-phase=off] img.pet').first.get_attribute('src').endswith('/pet-sleep.webp')
        assert page.evaluate("""() => {
          const {model,demo,sampleTime}=FridgePetCourse;
          return model(demo,sampleTime(820)).phase==='next' &&
            model(demo,sampleTime(935)).phase==='next' &&
            model({...demo,courses:[]},sampleTime(900)).title==='还没导入课表' &&
            model({...demo,teachingDays:[{date:'2026-12-03',sourceDate:''}]},sampleTime(900)).phase==='off';
        }""")
        browser.close()
    s.shutdown()
print('PASS active/next/tomorrow slip switching, schedule boundaries, no progress track and both small widget shapes.')
