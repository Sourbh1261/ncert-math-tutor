import csv,json,sys
tag,f=sys.argv[1],sys.argv[2]
d=json.load(open(f'labels2_{tag}.json'))
rows=list(csv.DictReader(open(f,encoding='utf-8-sig'))); flds=list(rows[0].keys())
assert len(d)==len(rows),(len(d),len(rows))
for i,r in enumerate(rows): r['label']=d[str(i)]
w=csv.DictWriter(open(f,'w',newline='',encoding='utf-8-sig'),fieldnames=flds); w.writeheader(); w.writerows(rows)
from collections import Counter; print(f,Counter(r['label'] for r in rows))
