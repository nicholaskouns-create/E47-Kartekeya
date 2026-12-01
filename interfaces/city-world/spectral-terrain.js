// CITY-SPECTRAL-TERRAIN-1.0 — pure browser/Node mathematics, no renderer.
export function normalizeHeightField(input) {
  const n=Number(input.samples), span=Number(input.spanM??input.span);
  const values=input.heightsM??input.heights;
  if(!Number.isInteger(n)||n<3||n>513||!Number.isFinite(span)||span<=0||!values||values.length!==n*n)
    throw Error('Expected square measured height field, 3..513 samples and positive spanM');
  const heights=new Float64Array(n*n);
  for(let i=0;i<heights.length;i++){const v=Number(values[i]);if(!Number.isFinite(v))throw Error('Nonfinite elevation at '+i);heights[i]=v}
  return {heights,samples:n,spanM:span,origin:input.origin??input.center??null,source:input.source??'unattributed',datum:input.datum??'unspecified',measured:input.procedural!==true};
}
export function diffuse(h,n,{steps=24,epsilon=0.15}={}) {
  if(h.length!==n*n||!Number.isInteger(steps)||steps<0||steps>2000||epsilon<0||epsilon>0.25)throw Error('unstable grid parameters');
  let a=Float64Array.from(h),b=new Float64Array(a.length);
  for(let t=0;t<steps;t++){
    for(let y=0;y<n;y++)for(let x=0;x<n;x++){
      const k=y*n+x,c=a[k];
      // Neumann/zero-flux boundaries, degree-weighted graph Laplacian.
      let sum=0;
      if(x>0)sum+=c-a[k-1];
      if(x<n-1)sum+=c-a[k+1];
      if(y>0)sum+=c-a[k-n];
      if(y<n-1)sum+=c-a[k+n];
      b[k]=c-epsilon*sum;
    }
    [a,b]=[b,a];
  }
  return a;
}
export function decompose(input,options={}) {
  const t=normalizeHeightField(input),smooth=diffuse(t.heights,t.samples,options);
  const local=Float64Array.from(t.heights,(h,i)=>h-smooth[i]);
  let maxError=0,min=Infinity,max=-Infinity,reliefMin=Infinity,reliefMax=-Infinity;
  for(let i=0;i<local.length;i++){
    maxError=Math.max(maxError,Math.abs(smooth[i]+local[i]-t.heights[i]));
    min=Math.min(min,t.heights[i]);max=Math.max(max,t.heights[i]);
    reliefMin=Math.min(reliefMin,local[i]);reliefMax=Math.max(reliefMax,local[i]);
  }
  return {...t,regional:smooth,local,min,max,reliefMin,reliefMax,maxReconstructionError:maxError};
}
export function slopeAt(field,n,span,x,y) {
  const i=Math.min(n-1,Math.max(0,x)),j=Math.min(n-1,Math.max(0,y)),step=span/(n-1);
  const lo=(u,v)=>field[v*n+u];
  const dx=(lo(Math.min(n-1,i+1),j)-lo(Math.max(0,i-1),j))/
    ((Math.min(n-1,i+1)-Math.max(0,i-1))*step);
  const dy=(lo(i,Math.min(n-1,j+1))-lo(i,Math.max(0,j-1)))/
    ((Math.min(n-1,j+1)-Math.max(0,j-1))*step);
  return {grade:Math.hypot(dx,dy),degrees:Math.atan(Math.hypot(dx,dy))*180/Math.PI};
}
