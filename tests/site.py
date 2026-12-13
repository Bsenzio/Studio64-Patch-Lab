from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8364/'
case=next((k for k in ['electrician','sunscreen'] if base.rstrip('/').endswith('/'+k)),'seashell')
source_count=dict(seashell=535010,electrician=4699,sunscreen=890278)[case]
docs=Path('docs')/('' if case=='seashell' else case)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
    p=browser.new_page(viewport=dict(width=1440,height=1050),device_scale_factor=1)
    errors=[]
    p.on('pageerror',lambda exc: errors.append(str(exc)))
    def log(m):
        if m.type in ('warning','error'): print(m.type,m.text[:160])
        if m.type=='error': errors.append((m.text[:160],m.location.get('url','')))
    p.on('console',log)
    p.on('response',lambda r: errors.append((r.url,r.status)) if r.status>=400 else None)
    p.goto(base,timeout=90000)
    p.wait_for_timeout(1800)
    print(p.locator('#status').inner_text(),p.locator('.stage').all_inner_texts(),errors)
    assert p.locator('body').get_attribute('data-case')==case
    assert p.locator('.cases a').count()==3 and p.locator('.cases [aria-current]').count()==1
    p.wait_for_selector(f'.stage[data-triangles="{source_count}"]',timeout=120000)
    p.wait_for_function("document.querySelectorAll('.stage[data-triangles=\"224\"]').length===3")
    p.wait_for_function("document.querySelectorAll('#sim canvas').length==6")
    p.screenshot(path=f'../{case}-desktop.png')
    if 'preview' in sys.argv:sys.exit()
    import io
    from PIL import Image
    import numpy as np
    def ready():
        p.wait_for_function("!document.querySelector('#run').textContent.includes('Cancel')",timeout=90000)
    def check_pixels(names):
        data=p.locator('#sim canvas').evaluate_all("cs=>cs.slice(1).map(c=>Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data))")
        arrays=[np.array(x).reshape(-1,4)[:,:3] for x in data]
        for k,name in enumerate(names):
            val,diff=arrays[2*k+1:2*k+3]
            assert np.array_equal(diff,np.minimum(255,8*abs(arrays[0]-val)))
            assert np.any(diff)
            if name:
                assert np.array_equal(val,np.array(Image.open(docs/f'assets/textures/{name}.png')).reshape(-1,3))
    assert p.locator('#numbers tr').count()==4
    assert p.locator('.summary tbody tr').count()==3
    ready();check_pixels(['nlm','adaptive'])
    print('Published textures and absolute differences match')
    def snap(name):
        data=p.locator('#'+name+' canvas').screenshot()
        return np.asarray(Image.open(io.BytesIO(data)),dtype=np.int16)
    def same(a,b):
        # Chrome's compositor can dither identical frames by one 8-bit level.
        return np.max(np.abs(a-b))<=1
    def changed(a,b):
        return np.mean(np.abs(a-b))>0.5
    def drag(button='left'):
        r=p.locator('#low canvas').bounding_box()
        x,y=r['x']+.5*r['width'],r['y']+.5*r['height']
        p.mouse.move(x,y);p.mouse.down(button=button);p.mouse.move(x+48,y+25,steps=3);p.mouse.up(button=button)
    x,y=snap('low'),snap('adaptive')
    drag()
    a,b=snap('low'),snap('adaptive')
    assert changed(x,a) and changed(y,b)
    p.mouse.wheel(0,-100);p.wait_for_timeout(450)
    assert changed(a,snap('low'))
    p.click('#sync');before=snap('adaptive');start=snap('low');drag('right')
    assert same(before,snap('adaptive')) and changed(start,snap('low'))
    p.click('#sync');p.click('#reset')
    assert same(x,snap('low'))
    textured_high=snap('high')
    for mode in ['Wireframe','Geometry','GLB materials','Textured']:
        p.select_option('#mode',label=mode)
        if mode=='GLB materials':assert changed(snap('high'),textured_high)
        elif mode!='Textured':assert changed(snap('low'),x)
    p.select_option('#filter',label='Nearest')
    # A narrow silhouette can change strongly on a small portion of the canvas.
    delta=np.abs(snap('low')-x)
    print('Sampling change',delta.mean(),np.count_nonzero(delta.max(axis=2)>8),'pixels over 8 levels')
    assert np.count_nonzero(delta.max(axis=2)>8)>100
    print('Camera sync, rotate, zoom, independent pan, reset, modes and filtering passed')
    for tab in p.locator('#tabs button').all():
        tab.click()
        p.wait_for_function("Array.from(document.querySelectorAll('#maps img')).every(i=>i.naturalWidth>0)")
        p.click('#plus');p.click('#pixel');p.click('#fit')
    for k in range(8):
        p.select_option('#angle',str(k))
        p.wait_for_function("Array.from(document.querySelectorAll('#views img')).every(i=>i.naturalWidth>0)")
    for n in ['32','128','256']:
        p.select_option('#res',n);p.select_option('#patch','3');p.select_option('#search','7')
        p.click('#run');ready()
        assert p.locator('#sim canvas').count()==6
    p.select_option('#res','32')
    p.set_input_files('#upload',docs/'assets/textures/low.png')
    p.wait_for_function("document.querySelector('#methodChoice').disabled")
    ready();check_pixels([None])
    p.click('#shell');ready()
    print('All UV tabs, renders, resolutions and image upload passed')
    p.click('#about');p.click('button.close')
    for link in p.locator('a[download]').all():
        href=link.get_attribute('href')
        with p.expect_download(timeout=120000) as info:link.click()
        actual=info.value.path().read_bytes()
        expected=(docs/href).read_bytes()
        if href.endswith('.json'):
            # Windows regeneration can write CRLF before Git normalizes to LF.
            actual=actual.replace(b'\r\n',b'\n')
            expected=expected.replace(b'\r\n',b'\n')
        assert actual==expected,href
    print('All downloads matched (JSON line endings normalized)')
    p.set_viewport_size(dict(width=390,height=844))
    p.evaluate('window.scrollTo(0,0)');p.wait_for_timeout(400)
    p.screenshot(path=f'../{case}-mobile.png',full_page=True)
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors,errors
    print('No page errors or HTTP failures')
    browser.close()
