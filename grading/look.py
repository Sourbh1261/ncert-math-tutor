import json,sys
k=json.load(open('known_all.json'))
for q in sys.argv[1:]:
    for qq,a,l in k:
        if qq.endswith(q) and not a.startswith('NOFINAL'): print(q,l,a[:110])
