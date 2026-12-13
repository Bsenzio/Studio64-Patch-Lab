"""Run with the path of the Studio64G mksprite executable."""
from glb import *
import re,sys,subprocess,tempfile,shutil
tool=Path(sys.argv[1]).resolve()
rows=[]
for case in HASHES:
    a=ROOT/'docs'/('' if case=='seashell' else case)/'assets'
    dest=a/'n64/neural'
    dest.mkdir(exist_ok=True)
    for n in [32,64]:
        for fmt in ['CI4','CI8','RGBA16']:
            for m in range(7):
                name=f'm{m}-{n}'
                src=a/f'textures/neural/{name}.png'
                with tempfile.TemporaryDirectory(dir='.') as tmp:
                    p=subprocess.run([tool,'-v','-c','0','-f',fmt,'-o',os.path.relpath(tmp),src.relative_to(ROOT).as_posix()],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                    match=re.search(r'TMEM required: (\d+) bytes',p.stdout)
                    if not match:raise RuntimeError((p.returncode,p.stdout))
                    tmem=int(match[1])
                    rec=dict(case=case,n=n,key=f'm{m}',fmt=fmt,tmem=tmem,exit=p.returncode)
                    if tmem<=4096:
                        p.check_returncode()
                        sprite=dest/f'{name}.{fmt.lower()}.sprite'
                        shutil.copyfile(next(Path(tmp).glob('*.sprite')),sprite)
                        rec['bytes']=sprite.stat().st_size
                    rows.append(rec)
            print(rows[-1],flush=True)
(ROOT/'docs/neural/sdk.json').write_text(json.dumps(rows,indent=2)+'\n',newline='\n')
