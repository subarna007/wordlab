// Original run_solver.py strategy: open "tares", then max entropy searching only remaining candidates.
const S=require('./solver-core.js'),fs=require('fs');
const allowed=fs.readFileSync('../data/allowed_words.txt','utf8').split(/\s+/).filter(w=>w.length===5);
const answers=fs.readFileSync('../data/possible_words.txt','utf8').split(/\s+/).filter(w=>w.length===5);
S.load(allowed);const all=answers.map(w=>S.id(w));
const pick=c=>{let b=c[0],bh=-1;for(const g of c){const h=S.entropy(g,c);if(h>bh){bh=h;b=g}}return b};
let tot=0,fail=0;const d=Array(10).fill(0);
for(const a of all){let c=all,g=S.id('tares'),n=1;while(true){const p=S.pattern(g,a);if(p===242)break;c=S.filter(c,g,p);n++;g=pick(c);if(n>9)break}tot+=n;d[n]++;if(n>6)fail++}
console.log('orig avg',(tot/all.length).toFixed(3),'fails',fail,d.slice(1).join(' '));
