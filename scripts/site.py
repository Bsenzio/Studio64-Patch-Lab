"""Generate three independently linkable GitHub Pages from one shared template."""
import json, csv
from pathlib import Path

root=Path(__file__).resolve().parents[1]/'docs'
cases={
    'seashell': ('Spiral seashell','4 × 2048²',
        'The original shell has four maps, including emission. We use just the base color in matched renders.',
        'The spiral bands lost contrast in both filters. Plain reprojection led on all three metrics in every view. Adaptive NLM recovered 0.063 dB on average relative to conventional NLM.'),
    'electrician': ('Electrician','3 × 2048²',
        'The source has detached parts. For the reduced geometry we removed components smaller than 0.065 source units across their bounding-box diagonal and repaired open boundaries. The source for color transfer stays intact. All four views use a 2× display scale to match the other models’ framing.',
        'The helmet and workwear remain visible, but fine facial detail largely disappears. Plain reprojection scored best in every view. Adaptive NLM gained 0.099 dB on average over conventional NLM.'),
    'sunscreen': ('Surreal sunscreen','2 × 4096² + 1 × 2048²',
        'The base-color and normal maps each measure 4096 × 4096. The metallic-roughness map is 2048 × 2048. Matched renders use the base color alone, with identical lighting across methods.',
        'The label becomes unreadable at 64 × 64. Plain reprojection had the highest mean PSNR and SSIM. Adaptive NLM led plain reprojection on SSIM in five views, but trailed by 0.000014 on average.'),
}
def folder(key):
    return '' if key=='seashell' else key+'/'
def metric(key,record):
    return json.loads((root/folder(key)/'assets/metrics'/(record+'.json')).read_text())
template=Path(__file__).with_name('site-template.html').read_text(encoding='utf8')
with (root/'paper/comparison.csv').open('w',newline='',encoding='utf8') as fp:
    keys=['triangles','vertices','side','maps','rgb_bytes','glb_bytes','coverage','area_error_bits','psnr','ssim','mae']
    writer=csv.writer(fp,lineterminator='\n')
    writer.writerow(['model','variant','triangles','vertices','base_color_side_px',*keys[3:],'median_filter_ms'])
    for key in cases:
        filters=metric(key,'filters')
        for method,row in metric(key,'results').items():
            writer.writerow([key,method,*[row.get(k) for k in keys],filters.get(method,{}).get('median_ms')])
for index,(case,(name,maps,detail,finding)) in enumerate(cases.items(),1):
    home='../' if folder(case) else './'
    rows=tabs=''
    for i,(other,(title,*_)) in enumerate(cases.items(),1):
        data=metric(other,'results')
        url=home+folder(other)
        current=' aria-current="page"' if case==other else ''
        tabs+=f'<a href="{url}"{current}><img alt="" src="{url}assets/figures/plate-high.webp"><span><small>Experiment 0{i}</small>{title}</span></a>'
        delta=''.join(f'<td>{data["adaptive"][m]-data[k][m]:+.{digits}f}</td>'
                      for m,digits in [('psnr',3),('ssim',6)] for k in ['low','nlm'])
        rows+=f'<tr><td><a href="{url}#results">{title}</a></td><td>{data["high"]["triangles"]:,}</td>{delta}</tr>'
    hi=metric(case,'results')['high']
    repair=('<p class="muted">The original contains two zero-length normals. We retained both in the experiment. '
            '<a href="assets/models/repaired.glb" download="electrician-repaired.glb">Download a copy with repaired normals</a> '
            'for stricter importers.</p>' if case=='electrician' else '')
    html=template.replace('@REPAIR@',repair)
    for key,value in dict(NAME=name,SHORT=case,ROOT=home,TRIS=f'{hi["triangles"]:,}',SIDE=hi['side'],
        MAPS=maps,SCALE=2 if case=='electrician' else 1,CASE=case,DETAIL=detail,CHARTS=metric(case,'preparation')['charts'],
        NUMBER=f'{index:02}',TABS=tabs,SUMMARY=rows,FINDING=finding).items():
        html=html.replace('@'+key+'@',str(value))
    assert '@' not in html
    (root/folder(case)/'index.html').write_text(html,encoding='utf8',newline='\n')
