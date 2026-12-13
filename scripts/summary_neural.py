"""Consolidate timing and quality readouts once both measurement blocks exist."""
import csv, json
import numpy as np
from glb import ROOT, HASHES
lab=ROOT/'docs/neural'
def load(name):
    return json.loads((lab/(name+'.json')).read_text())
main=load('results')
timed=load('interleaved')
training=load('training')
imports=load('workshop/imports')
def pick(data,k,m,n=64):
    return next(x for x in data if x['case']==k and x['key']==m and x['n']==n)

def avg(m,field='psnr',n=64):
    return np.mean([pick(timed if field=='ms' else main,k,m,n)[field] for k in HASHES])

lines=[]
def table(head,rows):
    lines.append('| '+' | '.join(head)+' |')
    lines.append('|---'+'|---:'*(len(head)-1)+'|')
    for r in rows:lines.append('| '+' | '.join(map(str,r))+' |')
    lines.append('')

merged=[]
for r in timed:
    x=pick(main,r['case'],r['key'],r['n'])
    merged.append(dict(case=r['case'],side=r['n'],method=r['key'].upper(),median_ms=r['ms'],
        q1_ms=r['p25'],q3_ms=r['p75'],sequential_ms=x['ms'],train_seconds=x.get('train_s'),
        **{k:x[k] for k in ('psnr','ssim','lpips','mae','edge_mae','iou','interior','seam','glb_bytes')}))
with (lab/'primary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,list(merged[0]),lineterminator='\n')
    w.writeheader();w.writerows(merged)
lines.append('Values below give each object equal weight. The [42 primary rows](../docs/neural/primary.csv) keep each model and size separate. Times are means of per-object medians. All quality columns except the last refer to 64².\n')
body=[]
for j in range(7):
    m=f'm{j}'
    body.append([m.upper(),f"{avg(m,'ms'):.3f}",f"{avg(m,'ms',32):.3f}",f"{avg(m):.5f}",
        f"{avg(m,'ssim'):.6f}",f"{avg(m,'lpips'):.5f}",f"{avg(m,'mae'):.4f}",f"{avg(m,'edge_mae'):.4f}",f"{avg(m,'seam'):.3f}",f"{avg(m,'psnr',32):.4f}"])
table(['Method','64² ms','32² ms','PSNR dB','SSIM','LPIPS','MAE','Gradient','Seam jump','32² dB'],body)
body=[]
for i,k in enumerate(HASHES):
    a=ROOT/'docs'/('' if i==0 else k)/'assets'
    b=json.loads((a/'metrics/preparation.json').read_text())
    l=json.loads((a/'metrics/results.json').read_text())['low']
    x=pick(main,k,'m0')
    conf=np.fromfile(a/'uv/field-64.bin','<f4').reshape(-1,11)
    body.append([k,l['vertices'],b['charts'],f"{b['occupied64']/4096:.2%}",f"{l['area_error_bits']:.4f}",f"{b['mean_gap_fraction']:.3%}",
        f"{1-conf[conf[:,0]>0,9].mean():.3f}",f"{x['iou']:.4f}",x['seam_edges']])
table(['Source','Vertices','Charts','64² occupancy','UV error bits','Mean gap / diagonal','Confidence','Silhouette IoU','Seam pairs'],body)
lines.append('UV error is area-weighted absolute log2 relative area distortion. Occupancy counts valid majority-chart footprints after downsampling. Gap is measured at 256². Confidence is measured on the 64² field. Each method inherits identical silhouette error (1 − IoU).\n')
body=[]
for j in range(3,7):
    r=[x for x in training if x['m']==j]
    body.append([f'M{j}',r[0]['parameters'],r[0]['bytes'],f"{np.mean([x['seconds'] for x in r]):.3f}",f"{avg(f'm{j}'):.5f}",f"{avg(f'm{j}b'):.5f}"])
table(['Method','Parameters','Checkpoint bytes','Mean train s','Seed 64 dB','Seed 2026 dB'],body)
lines.append(f"The 24 runs took {sum(x['seconds'] for x in training):.2f} s inside the training loops. Peak process working sets were {max(x['peak_process_bytes'] for x in training)/1048576:.1f} MiB during training and {load('device')['peak_benchmark_bytes']/1048576:.1f} MiB during generation and timing. The electrician shifted from {pick(main,'electrician','m6')['psnr']:.4f} to {pick(main,'electrician','m6b')['psnr']:.4f} dB when the seed changed.\n")
lines.append('### Ablations at 64²\n')
body=[]
for m,label in [('m0','Area bake'),('m1','3 × 3, search 21, h 18'),('small','Search 7'),('weak','Strength 9'),('strong','Strength 36'),('wide','Patch 9'),('legacy','Adaptive without gradient'),('m2','Adaptive with gradient'),('pre256','Filter then reduce'),('post64','Reduce then filter'),('m5','Geometry attention'),('drop-mask','Disable mask'),('drop-normal','Zero normals'),('drop-bend','Zero bend'),('qfirst','RGB555 before and after M1'),('rgba16-m1','RGB555 after M1')]:
    body.append([label,*[f"{pick(main,k,m)['psnr']:.4f}" for k in HASHES],f"{avg(m):.4f}",f"{avg(m,'ssim'):.6f}"])
table(['Change','Shell dB','Electrician dB','Sunscreen dB','Mean dB','Mean SSIM'],body)
lines.append(f"The geometry removals are inference interventions on the trained M5 checkpoint. Removing the hard mask sends {avg('drop-mask','cross'):.1%} of weight outside the query chart and changes mean PSNR by {avg('drop-mask')-avg('m5'):+.5f} dB. The mask guarantees isolation, with no consistent quality advantage. M4 assigns {avg('m4','cross'):.1%} outside the chart. A high weight alone does not establish useful information transfer. M5's {avg('m5')-avg('m0'):+.4f} dB margin over M0 on seed 64 vanishes on repetition. The simplest neural option, M3, was the fastest trained method.\n")
lines.append(f"Filtering before reduction changes mean PSNR by {avg('pre256')-avg('post64'):+.4f} dB at {np.mean([pick(main,k,'pre256')['ms'] for k in HASHES])/np.mean([pick(main,k,'post64')['ms'] for k in HASHES]):.1f}× the order-test time. Both paths begin with the rounded 256² projection. Their windows match in texels, so they span different physical areas. No setting was selected on these test scores.\n")
table(['64² color simulation','RGB8 dB','CI4 dB','CI8 dB','RGBA16 dB'],[[f'M{j}',*[f"{avg(fmt+'m'+str(j)):.4f}" for fmt in ('','ci4-','ci8-','rgba16-')]] for j in range(7)])
report=ROOT/'research/NEURAL.md'
s=report.read_text(encoding='utf-8-sig')
start=s.index('## Measurements')
end=s.index('### How to read the time comparison')
report.write_text(s[:start]+'## Measurements\n\n'+'\n'.join(lines)+'\n'+s[end:],encoding='utf8',newline='\n')
