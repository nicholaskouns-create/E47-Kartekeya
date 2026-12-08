const assert=require('node:assert/strict');const f=require('./quinary-pi.js');const fs=require('node:fs');
const gcd=(a,b)=>b?gcd(b,a%b):a;
function add([a,b],[c,d]){let p=a*d+b*c,q=b*d,g=gcd(p,q);return [p/g,q/g]}
function eq(x,y){assert.equal(x[0]*y[1],x[1]*y[0])}
function dec(s){let n=0n;for(let d of s)n=5n*n+BigInt(d);return n}
let t=[1n,1n],L=[2n,1n],records=[];
for(let n=0n;n<=64n;n++){let next=[t[0]*(n+1n),t[1]*(2n*n+3n)];if([0n,1n,10n,20n,47n,64n].includes(n)){let r=f(n.toString(5));eq(r.lower.map(dec),L);eq(r.width.map(dec),[4n*next[0],next[1]]);eq(r.upper.map(dec),add(L,[4n*next[0],next[1]]));records.push(r)}let g=gcd(...next);t=next.map(x=>x/g);L=add(L,[2n*t[0],t[1]])}
fs.writeFileSync(__dirname+'/quinary-receipt.json',JSON.stringify(records,null,2));console.log('18 exact fraction comparisons passed');
