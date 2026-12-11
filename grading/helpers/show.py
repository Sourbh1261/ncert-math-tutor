import csv,sys
a,b=int(sys.argv[1]),int(sys.argv[2])
r=list(csv.DictReader(open('to_label_eval_think_recite_seed42.csv',encoding='utf-8-sig')))
for i,x in enumerate(r[a:b],a):
    print(f"#{i} {x['question_id'][9:]} | Q: {x['question'][:110]!r}\n   REF: {x['reference_answer'][:130]!r}\n   ANS: {x['final_answer'][:170]!r}  [sug={x['suggestion']}]")
