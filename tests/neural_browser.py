"""Pass an HTTP base path ending in /."""
import sys
from playwright.sync_api import sync_playwright
base=sys.argv[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
    for case,n in [('seashell',64),('electrician',32),('sunscreen',64)]:
        p=b.new_page(viewport=dict(width=1440,height=1000))
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 else None)
        p.goto(base+'neural/?model='+case+'&n='+str(n),wait_until='domcontentloaded',timeout=90000)
        try:
            p.wait_for_function("document.querySelectorAll('.stage[data-triangles]').length==8",timeout=120000)
            assert p.locator('.stage[data-triangles="224"]').count()==7
            p.screenshot(path='../'+case+'-new.png')
            p.select_option('#mode',label='Wireframe')
            p.select_option('#filter',label='Nearest')
            p.click('#sync')
            assert p.get_attribute('#sync','aria-pressed')=='false'
            p.click('#reset')
            p.select_option('#before','m0')
            p.select_option('#yaw','5')
            assert p.get_attribute('#left','src').endswith(f'm0-{n}-5.png')
            p.select_option('#mapmode',index=1)
            p.locator('#guides').scroll_into_view_if_needed()
            p.wait_for_function("document.querySelector('#maps figure:last-child img').naturalWidth>0")
            assert p.locator('#photos img').count()==4
            p.set_viewport_size(dict(width=390,height=844))
            p.evaluate("window.scrollTo(0,0)")
            p.wait_for_timeout(800)
            p.screenshot(path='../'+case+'-mobile-new.png')
            assert p.evaluate("document.documentElement.scrollWidth<=390")
            assert not errors,errors
            print(case,n,'OK',flush=True)
        finally:
            print(errors,flush=True)
            p.close()
    b.close()
