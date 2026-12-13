// The same implementation runs in Node for publication and in a browser worker.
// Field rows are [chart, R,G,B, Nx,Ny,Nz, bend, stretch, gap, nearestValidIndex].
export function samples(n, field, pixels) {
  const data = new Uint8ClampedArray(n*n*4);
  for (let i=0;i<n*n;i++) {
    const j=field ? field[i*11+10] : i;
    for(let c=0;c<3;c++) data[4*i+c]=field ? field[j*11+1+c] : pixels[i*4+c];
    data[i*4+3]=255;
  }
  return data;
}

export function filter(src,n,g,{patch,search,h,fixedGuide=false},adaptive=false) {
  if(adaptive && !g) throw Error('Geometry field required');
  const out=src.slice(), s=search>>1, hist=[0,0,0,0];
  for(let i=0;i<n*n;i++) {
    const a=i*11, chart=g ? g[a] : 1;
    if(!chart) continue;
    const x=i%n,y=Math.floor(i/n);
    const r=adaptive && !fixedGuide ? Math.min(patch>>1,4-Math.min(3,Math.floor(4*Math.max(g[a+7],g[a+8])))) : patch>>1;
    hist[r-1]++;
    let red=0,green=0,blue=0,total=0;
    for(let v=Math.max(0,y-s);v<=Math.min(n-1,y+s);v++)
      for(let u=Math.max(0,x-s);u<=Math.min(n-1,x+s);u++) {
        const j=v*n+u,b=j*11;
        if(g && g[b]!==chart) continue;
        let d=0,count=0;
        const left=Math.max(-r,-x,-u), right=Math.min(r,n-1-x,n-1-u);
        const bottom=Math.min(r,n-1-y,n-1-v);
        for(let dy=Math.max(-r,-y,-v);dy<=bottom;dy++)
          for(let dx=left;dx<=right;dx++){
            const p=i+dy*n+dx,q=j+dy*n+dx;
            if(g && (g[p*11]!==chart || g[q*11]!==chart)) continue;
            for(let c=0;c<3;c++) d+=(src[4*p+c]-src[4*q+c])**2;
            count++;
          }
        d/=3*count*255*255;
        if(adaptive) {
          const normal=Math.max(0,1-g[a+4]*g[b+4]-g[a+5]*g[b+5]-g[a+6]*g[b+6])/2;
          d+=.12*normal+.03*(g[a+7]-g[b+7])**2+.02*(g[a+8]-g[b+8])**2+.04*(g[a+9]-g[b+9])**2;
        }
        const w=Math.exp(-d/((h/255)**2));
        total+=w; red+=w*src[4*j]; green+=w*src[4*j+1]; blue+=w*src[4*j+2];
      }
    out[4*i]=red/total; out[4*i+1]=green/total; out[4*i+2]=blue/total;
  }
  if(g) for(let i=0;i<n*n;i++) if(!g[11*i])
    for(let c=0;c<3;c++) out[4*i+c]=out[4*g[11*i+10]+c];
  return {out,hist};
}

export function difference(src,dst) {
  return src.map((x,i)=>i%4===3 ? 255 : Math.min(255,8*Math.abs(x-dst[i])));
}
