import csv,sys
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
r=list(csv.DictReader(open(f,encoding='utf-8-sig')))
for i,x in enumerate(r[a:b],a):
    print(f"#{i} {x['question_id'][9:]} | Q: {x['question'][:90]!r}\n   REF: {x['reference_answer'][:110]!r}\n   ANS: {x['final_answer'][:130]!r} [{x['suggestion']}]")
