import json,sys,os
# usage: lab2.py tag START END default "idx:label ..."   (accumulates in labels2_<tag>.json)
tag,a,b,df=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
ex=dict((int(x.split(':')[0]),x.split(':')[1]) for x in sys.argv[5].split()) if len(sys.argv)>5 else {}
f=f'labels2_{tag}.json'; d=json.load(open(f)) if os.path.exists(f) else {}
for i in range(a,b): d[str(i)]=ex.get(i,df)
json.dump(d,open(f,'w')); print(len(d))
