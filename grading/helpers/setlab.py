import json,sys,os
# usage: setlab.py START "labels string like c c i p"
f='labels_work.json'
d=json.load(open(f)) if os.path.exists(f) else {}
s=int(sys.argv[1]);L=sys.argv[2].split()
for i,l in enumerate(L,s):
    assert l in 'cpi'
    d[str(i)]=l
json.dump(d,open(f,'w'));print(len(d),'labels stored; last index',s+len(L)-1)
