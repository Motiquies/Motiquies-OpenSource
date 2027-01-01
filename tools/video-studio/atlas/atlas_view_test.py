"""Headless, offline QA for the route-card edition. Uses a fresh, muted browser profile."""
import argparse
import json
import os
from pathlib import Path
import tempfile

from playwright.sync_api import sync_playwright
from atlas_viewer import PREVIEW


def measure(page):
    """Check viewport clipping and controls that may wrap or overflow their cards."""
    report = page.evaluate("""()=>{
      const elements = [...document.querySelectorAll(
         'button,a,.head,.screen,#watch,.controls,.cue,.railFoot,.transport,.item,.route,.block,.switch,h1,h2,input,select'
      )]
      const bad=elements.filter(e=>{
        const b=e.getBoundingClientRect()
        return !e.classList.contains('skip') && b.width>1 &&
               (b.left<-.6||b.right>innerWidth+.6||e.clientWidth>0&&e.scrollWidth>e.clientWidth+3)
      }).map(e=>[e.id||e.className||e.tagName,e.clientWidth,e.scrollWidth]).slice(0,6)
      const visible=[...document.querySelector('.controls').children].filter(e=>e.offsetWidth>0)
      const centers=visible.map(e=>e.offsetTop+e.offsetHeight/2)
      const overlap=visible.slice(1).some((el,i)=>el.getBoundingClientRect().left+1<visible[i].getBoundingClientRect().right)
      const split=[...document.querySelectorAll('.route .start')].filter(e=>e.offsetHeight>25)
      bad.push(...split.map(e=>'wrapped '+e.textContent))
      const row=Math.max(...centers)-Math.min(...centers)
      const screen=document.querySelector('video').getBoundingClientRect()
      return {bad,overlap,row, width:innerWidth, height:innerHeight, scroll:document.documentElement.scrollWidth,
              ratio:screen.width/screen.height, bottom:Math.round(document.getElementById('watch').getBoundingClientRect().bottom)}
    }""")
    assert report['scroll']==report['width'] and not report['bad'], report
    assert not report['overlap'] and report['row']<3,report
    assert abs(report['ratio']-16/9)<.01,report
    return report


def ready(page,key):
    page.wait_for_function("k=>current?.k===k&&pending===null&&video.readyState>=2&&!video.seeking",arg=key)
    assert not page.locator('#error').is_visible(),key
    assert page.evaluate('()=>!video.error && Math.abs(video.duration-current.frames/60)<.1'),key
    assert page.locator('#railList button').count()==page.evaluate('()=>wordView?current.cues.length:current.chapters.length')


def play_test(browser,url,folder,w,h,mobile=False):
    page=browser.new_page(viewport={'width':w,'height':h},has_touch=mobile,is_mobile=mobile,
                          locale='zh-CN',reduced_motion='reduce',offline=True,service_workers='block')
    page.set_default_timeout(15000)
    errors=[]
    net=[]
    page.on('pageerror',lambda ex:errors.append(str(ex)[:170]))
    page.on('request',lambda req: net.append(req.url[:40]) if not req.url.startswith(('file:','data:','blob:')) else None)
    page.on('console',lambda e:errors.append(e.text[:170]) if e.type=='error' else None)
    def operate(selector):
        el=page.locator(selector)
        el.tap() if mobile else el.click()

    result={'device':'touch' if mobile else 'keyboard','width':w}
    try:
        page.goto(url,wait_until='domcontentloaded')
        keys=page.evaluate("()=>db.episodes.map(e=>e.k)")
        start=page.evaluate('()=>startKey')
        ready(page,start)
        assert len(keys)==page.locator('#sections .item').count()
        assert page.evaluate('()=>document.querySelector(".home img").naturalWidth===540')
        assert not page.evaluate('()=>/prism/i.test(document.body.innerText)')
        assert len(keys)==len(set(keys))
        assert page.evaluate('()=>db.episodes.every(e=>e.related.every(k=>films.has(k)))')
        if '05' not in keys:assert page.locator('[data-key="05"]').count()==0
        assert all(page.locator('#sections [data-key="'+k+'"]').count()==1 for k in ('01B','01C','01D') if k in keys)
        report=measure(page)
        result['home']=report
        page.screenshot(path=folder/f'home-{w}.png')
        if mobile:
            for x,y in [(320,660),(360,720),(412,915),(768,1024),(844,390),(390,844)]:
                page.set_viewport_size({'width':x,'height':y})
                measure(page)
                if x in (320,768):page.screenshot(path=folder/f'home-{x}.png')
            page.set_viewport_size({'width':w,'height':h})
        else:
            for x,y in [(1920,1080),(1440,900),(1280,720),(1160,820),(1024,768),(881,778),(680,840),(500,820)]:
                page.set_viewport_size({'width':x,'height':y})
                report=measure(page)
                if x in (1440,1024):page.screenshot(path=folder/f'home-{x}.png')
            page.set_viewport_size({'width':w,'height':h})
        actual=[]
        for path,k in [('pc','01'),('mobile','06'),('fast','07'),('return','10')]:
            if k not in keys:continue
            operate('#routes [data-route="'+path+'"]')
            ready(page,k)
            page.wait_for_function('()=>!video.paused&&video.currentTime>.02')
            page.evaluate('()=>video.pause()')
            measure(page)
            chain=page.locator('#chain button').evaluate_all('nodes=>nodes.map(e=>e.dataset.key)')
            if k=='10':assert '07' not in chain and not page.locator('#branch [data-key="07"]').count(),chain
            actual.append([k,chain])
        result['routes']=actual
        if {'10','10A','13'}<=set(keys):
            # Tap a specific chapter and switch to its transcript, both seek against real media.
            operate('#railList button:nth-child(4)')
            ready(page,'10')
            page.evaluate('()=>video.pause()')
            frame=page.evaluate('()=>current.chapters[3][0]')
            assert abs(frame-page.evaluate('()=>fNow()'))<65
            operate('#text')
            assert page.locator('#railList button').count()==page.evaluate('()=>current.cues.length')
            operate('#railList button:nth-child(6)')
            ready(page,'10')
            page.evaluate('()=>video.pause()')
            at=page.evaluate('()=>fNow()')
            assert abs(at-page.evaluate('()=>current.cues[5][0]'))<65
            measure(page)
            page.screenshot(path=folder/f'words-{w}.png')
            if mobile:operate('#search')
            else:page.keyboard.press('/')
            page.locator('#query').fill('更新失败')
            assert page.locator('#hits button').first.get_attribute('data-key')=='10A'
            page.screenshot(path=folder/f'find-{w}.png')
            if mobile:operate('#hits button:first-child')
            else:
                page.keyboard.press('ArrowDown')
                assert page.evaluate('()=>document.activeElement.dataset.key')=='10A'
                page.keyboard.press('Enter')
            ready(page,'10A')
            operate('#back')
            ready(page,'10')
            assert page.evaluate('()=>video.paused') and abs(page.evaluate('()=>fNow()')-at)<=2
            operate('#rewind')
            ready(page,'10')
            assert abs(page.evaluate('()=>fNow()')-(at-600))<=2
            page.locator('#rate').select_option('0.75')
            assert page.evaluate('()=>video.playbackRate')==.75
            operate('#mute')
            assert page.evaluate('()=>video.muted')
            operate('#mute')
            if not mobile:
                page.locator('#stage').focus()
                page.keyboard.press('k')
                page.wait_for_function('()=>!video.paused')
                page.keyboard.press('k')
                page.wait_for_function('()=>video.paused')
                last=page.evaluate('()=>fNow()')
                page.keyboard.press('j')
                ready(page,'10')
                assert abs(page.evaluate('()=>fNow()')-max(0,last-600))<=2
                page.keyboard.press('l')
                ready(page,'10')
                assert abs(page.evaluate('()=>fNow()')-last)<=2
                page.locator('#scrub').focus()
                page.keyboard.press('ArrowRight')
                ready(page,'10')
                assert abs(page.evaluate('()=>fNow()')-last-300)<=2
                page.keyboard.press('Control+k')
                page.locator('#query').fill('未命中的测试词00000')
                assert page.locator('#hits button').count()==0
                page.keyboard.press('Escape')
                assert not page.locator('#dialog').is_visible()
                page.locator('#play').focus()
                page.keyboard.press('Tab')
                assert page.evaluate('()=>document.activeElement.id')=='rewind'
                page.keyboard.press('Enter')
                ready(page,'10')
            page.evaluate('()=>remember(true)')
            saved=page.evaluate("()=>JSON.parse(localStorage.getItem(recordKey))")
            assert saved and saved[0]=='10'
            page.reload(wait_until='domcontentloaded')
            ready(page,start)
            operate('#continue')
            ready(page,'10')
            page.evaluate('()=>video.pause()')
            assert abs(page.evaluate('()=>fNow()')-saved[1])<65
            page.locator('#guide summary').click()
            operate('#forgetAll')
            assert not page.evaluate('()=>localStorage.getItem(recordKey)')
            result['searchBackResume']='passed'
        if '07' in keys:
            # Search for text inside an actual spoken/subtitled line, not an episode shortcut.
            operate('#search')
            page.locator('#query').fill('QQ 正式群')
            match=page.locator('#hits [data-key="07"]:not([data-frame="0"])').first
            at=int(match.get_attribute('data-frame'))
            match.tap() if mobile else match.click()
            ready(page,'07')
            page.evaluate('()=>video.pause()')
            assert abs(page.evaluate('()=>fNow()')-at)<65
            result['inlineSearchFrame']=at
        if '01A' in keys:
            operate('#all')
            operate('#sections [data-key="01A"]')
            ready(page,'01A')
            page.evaluate('()=>video.pause()')
            assert page.evaluate('()=>video.currentTime<2')
            assert page.locator('#railList button').count()==page.evaluate('()=>current.chapters.length')
            result['01A']=page.locator('#railList button').count()
            for k in ('01B','01C','01D'):
                if k in keys:assert page.locator('#chain [data-key="'+k+'"]').count()==1
            operate('#railList button:last-child')
            ready(page,'01A')
            page.evaluate('()=>video.pause()')
            page.wait_for_function("()=>document.querySelector('#railList button:last-child').getAttribute('aria-current')==='true'")
            operate('#restart')
            ready(page,'01A')
            assert page.evaluate('()=>video.currentTime<2')
        if not mobile:
            for k in keys:
                page.evaluate('k=>navigate(k,0,{play:false,show:false})',k)
                ready(page,k)
                measure(page)
            result['opened']=keys
            if page.evaluate('()=>!!video.requestFullscreen'):
                operate('#fullscreen')
                page.wait_for_function('()=>document.fullscreenElement===video&&video.controls')
                page.evaluate('()=>document.exitFullscreen()')
                page.wait_for_function('()=>!document.fullscreenElement&&!video.controls')
                result['fullscreen']='passed'
            page.goto(url+'#07@91',wait_until='domcontentloaded')
            if '07' in keys:
                ready(page,'07')
                assert abs(page.evaluate('()=>video.currentTime')-91)<.1
        assert not errors and not net,(errors,net)
        result.update(network=len(net),errors=len(errors))
    except Exception:
        print('QA',w,errors,net,flush=True)
        page.screenshot(path=folder/f'failure-{w}.png')
        raise
    finally:page.close()
    return result


def qa(page,folder,executable):
    page=page.resolve(strict=True)
    folder=folder.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    os.environ['TMP']=os.environ['TEMP']=tempfile.tempdir=str(folder)
    out=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=str(executable),headless=True,
                                   args=['--disable-background-networking','--mute-audio'])
        try:
            for w,h,touch in ((1366,768,False),(390,844,True)):
                row=play_test(browser,page.as_uri(),folder,w,h,touch)
                print(json.dumps(row,ensure_ascii=False),flush=True)
                out.append(row)
        finally:browser.close()
    (folder/'qa.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--page',type=Path,default=PREVIEW)
    parser.add_argument('--folder',type=Path,default=PREVIEW.parent)
    parser.add_argument('--browser',type=Path,required=True)
    args=parser.parse_args()
    qa(args.page,args.folder,args.browser)
