from playwright.sync_api import sync_playwright
from PIL import Image
from pathlib import Path
import sys,numpy as np
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8397/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
    for folder in ['','electrician/','sunscreen/']:
        case=folder.rstrip('/') or 'seashell'
        p=browser.new_page(viewport=dict(width=1400,height=1050))
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('response',lambda r:errors.append((r.url,r.status)) if r.status>=400 else None)
        p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        p.goto(base+folder+'#patches',timeout=120000)
        p.wait_for_selector('#study-data button')
        p.wait_for_function("document.querySelectorAll('.stage[data-triangles]').length===4",timeout=120000)
        p.locator('#patches').screenshot(path='../study-'+case+'.png')
        for method in ['nlm','adaptive','guided']:
            p.select_option('#arm',method)
            for i,w in enumerate([3,5,7,9]):
                target='adaptive' if method=='guided' and w==3 else method
                f=Path('docs')/folder/f'assets/textures/w21-{target}-{w}.png'
                p.locator('#study-data button').nth(i).click()
                p.wait_for_function("""w=>document.querySelector('#status').textContent.includes('patch '+w+' · search 21')
                && document.querySelector('#run').textContent==='Run NLM' && document.querySelectorAll('#sim canvas').length===4""",arg=w,timeout=90000)
                actual=p.locator('#sim canvas').nth(2).evaluate("c=>Array.from(c.getContext('2d').getImageData(0,0,64,64).data)")
                assert np.array_equal(np.array(actual).reshape(64,64,4)[:,:,:3],np.array(Image.open(f))),f
            print(case,method,'4 worker matches',flush=True)
        p.select_option('#yaw','5')
        p.select_option('#look',index=1)
        p.wait_for_function("Array.from(document.querySelectorAll('#patch-grid img')).every(i=>i.naturalWidth===64)")
        p.select_option('#look',index=2)
        p.wait_for_function("document.querySelectorAll('#patch-grid canvas')[1].getContext('2d').getImageData(0,0,512,512).data.some((v,i)=>i%4!==3 && v>0)")
        p.select_option('#look',index=0)
        p.wait_for_function("Array.from(document.querySelectorAll('#patch-grid img')).every(i=>i.naturalWidth===512)")
        p.set_viewport_size(dict(width=390,height=844))
        p.select_option('#arm','adaptive')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.locator('#patches').screenshot(path='../study-mobile-'+case+'.png')
        assert not errors,errors
        p.close()
    browser.close()
