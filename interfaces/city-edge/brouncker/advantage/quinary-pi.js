/* Exact positive pi expansion using the existing linked-digit QVM. */
(function(root){'use strict';
const Q=typeof module!=='undefined'&&module.exports?require('./qvm.js'):root.QVM;
function reduce(p,q){const g=Q.gcd(p,q);return [Q.divmod(p,g).q,Q.divmod(q,g).q]}
function addF(x,y){return reduce(Q.add(Q.mul(x[0],y[1]),Q.mul(y[0],x[1])),Q.mul(x[1],y[1]))}
function mulF(x,y){return reduce(Q.mul(x[0],y[0]),Q.mul(x[1],y[1]))}
function bracket(n){n=Q.norm(n);if(n.startsWith('-'))throw Error('Nonnegative iteration required');let k='0',t=['1','1'],L=['2','1'];while(k!==n){t=mulF(t,[Q.add(k,'1'),Q.add(Q.mul('2',k),'3')]);L=addF(L,mulF(t,['2','1']));k=Q.add(k,'1')}
const next=mulF(t,[Q.add(k,'1'),Q.add(Q.mul('2',k),'3')]);const width=mulF(next,['4','1']);return {n,lower:L,upper:addF(L,width),width};}
if(typeof module!=='undefined'&&module.exports)module.exports=bracket;else root.quinaryPiBracket=bracket;
})(typeof globalThis!=='undefined'?globalThis:this);
