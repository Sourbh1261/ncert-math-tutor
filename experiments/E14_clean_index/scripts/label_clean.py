import csv, json
tl="to_label_eval_rev_clean_index_rag3.csv"
rows=list(csv.DictReader(open(tl,newline="",encoding="utf-8-sig")))
L={}
def s(idx,l):
    for i in idx: L[i]=l
# i = incorrect, c = correct, p = partial
s([0],'c'); s([1,2,3],'i'); s([4,5],'c'); s([6,7,8,9],'i'); s([10,11,12],'c'); s([13,14,15],'i'); s([16],'p')
s(range(17,26),'i'); s([26],'c'); s([27,28],'i'); s([29],'c'); s(range(30,36),'i'); s([36],'c'); s([37],'i'); s([38],'c')
s([39,40],'i'); s([41],'p'); s(range(42,46),'i'); s([46],'c'); s(range(47,60),'i'); s([60],'c'); s([61],'i'); s([62],'c')
s(range(63,83),'i'); s([83],'i'); s([84,85,86,87,88,89],'c'); s([90,91],'p'); s([92,93],'c'); s([94],'c')
s([95],'i'); s([96],'c'); s([97],'p'); s([98,99,100],'c'); s([101,102],'i'); s(range(103,117),'c'); s([117],'i'); s([118],'c'); s([119,120,121],'i'); s([122,123],'c')
s([124],'i'); s([125],'c'); s([126,127,128],'i'); s([129,130,131],'p'); s(range(132,137),'i'); s(range(137,141),'c'); s([141,142,144],'i'); s([143],'c')
s([145,146,147,148],'c'); s([149],'i'); s([150],'p'); s([151,152],'i'); s([153],'c'); s([154],'i'); s([155,156,157,158,159],'c'); s([160],'i'); s([161,162,163,164],'c')
s([165],'i'); s([166,167,168,169],'p'); s([170,171,172,173],'i'); s([174],'c'); s(range(175,184),'i')
# fixups/reasons
L[6]='i'
assert sorted(L)==list(range(len(rows))), (len(rows), [i for i in range(len(rows)) if i not in L])
for i,r in enumerate(rows): r["label"]=L[i]
w=csv.DictWriter(open(tl,"w",newline="",encoding="utf-8-sig"),fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump({str(i):L[i] for i in L},open("labels2_clean.json","w"))
import collections; print(len(rows),collections.Counter(L.values()))
