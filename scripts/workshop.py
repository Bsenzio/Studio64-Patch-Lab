"""Run with Studio64G's Python and pass its installation folder. Uses a disposable example."""
from pathlib import Path
import sys, tempfile, time, shutil, json, hashlib
source=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(source))
from PySide6.QtCore import QSettings, QEventLoop, QTimer
from PySide6.QtWidgets import QApplication
from app.asset_workshop import AssetWorkshop, read_glb, import_glb
def pump(ms):
    loop=QEventLoop()
    QTimer.singleShot(ms,loop.quit)
    loop.exec()
root=Path(__file__).resolve().parents[1]
dest=root/'docs/neural/workshop'
dest.mkdir(exist_ok=True,parents=True)
app=QApplication([])
app.setStyleSheet((source/'app/theme.qss').read_text(encoding='utf8'))
with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
    work=Path(tmp)
    shutil.copytree(source/'examples/hello_world',work/'lab',ignore=shutil.ignore_patterns('build','*.z64','.studio64-assets'))
    project=work/'lab/project.p64proj'
    w=AssetWorkshop(settings=QSettings(str(work/'settings.ini'),QSettings.Format.IniFormat))
    w.open(project,{})
    w.resize(1640,990)
    w.move(-5000,-5000)
    w.show()
    pump(700)
    stats=[]
    for key in ('seashell','electrician','sunscreen'):
        path=root/'docs'/('' if key=='seashell' else key)/'assets/models'
        for tag,filename,title in [('input','high',''),('area','low','M0 area'),('nlm','neural/m2-64','M2 NLM'),('hybrid','neural/m6-64','M6 hybrid')]:
            file=path/(filename+'.glb')
            if not file.exists():continue
            kwargs={} if not title else dict(source='Studio64',reference=original.name)
            start=time.perf_counter()
            folder=import_glb(project,read_glb(file),key.capitalize()+' '+title,**kwargs)
            elapsed=time.perf_counter()-start
            if not title:original=folder
            w.reload(folder)
            pump(3000 if not title else 1250)
            assert folder==w.folder and w.inspection
            assert (folder/'original.glb').read_bytes()==file.read_bytes()
            stats.append(dict(case=key,stage=tag,triangles=w.inspection.triangles,seconds=elapsed,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
            print(stats[-1],flush=True)
            assert w.grab().save(str(dest/f'{key}-{tag}.png'))
            (dest/'imports.json').write_text(json.dumps(stats,indent=2)+'\n',newline='\n')
    w.close()
    pump(200)
