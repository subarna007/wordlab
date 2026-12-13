import json,sys
src=open('index.src.html').read()
allowed=[w for w in open('../data/allowed_words.txt').read().split() if len(w)==5]
answers=[w for w in open('../data/possible_words.txt').read().split() if len(w)==5]
core=open('solver-core.js').read()
bench=open('bench.json').read()
out=src.replace('__CORE__',core).replace('__ALLOWED__',''.join(allowed)).replace('__ANSWERS__',''.join(answers)).replace('__BENCH__',bench)
open('../index.html','w').write(out);print(len(out))
