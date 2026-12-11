import json,sys
# usage: setidx.py START END default "idx:label idx:label ..."
f='labels_work.json';d=json.load(open(f))
a,b,df=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
ex=dict((int(x.split(':')[0]),x.split(':')[1]) for x in sys.argv[4].split()) if len(sys.argv)>4 else {}
for i in range(a,b+1): d[str(i)]=ex.get(i,df)
json.dump(d,open(f,'w'));print(len(d),max(map(int,d)))
