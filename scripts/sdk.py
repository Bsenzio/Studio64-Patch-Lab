"""Optional libdragon/Pyrite64 SDK check. Run from repo root with mksprite in PATH."""
import re,subprocess,tempfile,shutil,os,sys
from glb import *
tool=shutil.which('mksprite') or sys.argv[1]
dest=A/'n64'
dest.mkdir(exist_ok=True)
results={}
for model in ['low','nlm','adaptive']:
    results[model]={}
    for fmt in ['CI4','CI8','RGBA16']:
        with tempfile.TemporaryDirectory(dir='.') as tmp:
            folder=os.path.relpath(tmp)
            p=subprocess.run([tool,'-v','-c','0','-f',fmt,'-o',folder,(A/f'textures/{model}.png').relative_to(ROOT).as_posix()],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            print(model,fmt,p.stdout[-600:])
            value=re.search(r'TMEM required: (\d+) bytes',p.stdout)
            results[model][fmt]=int(value[1]) if value else None
            if fmt=='CI4':
                p.check_returncode()
                shutil.copyfile(next(Path(tmp).glob('*.sprite')),dest/(model+'.ci4.sprite'))
(dest/'sdk.json').write_text(json.dumps(results,indent=2),newline='\n')
