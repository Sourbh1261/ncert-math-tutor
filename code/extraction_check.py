"""CPU-only, read-only. 4a: per-chapter symbol counts in index chunks vs reference answers. 4b: question-text patterns that look like dropped symbols.
Writes extraction_check.md. Run from ncert_pilot/: python extraction_check.py"""
import csv, json, re, collections
B="benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv"
rows=list(csv.DictReader(open(B,encoding="utf-8-sig")))
ch=lambda s: int(re.search(r"CH(\d+)",s).group(1))
chunks=[json.loads(l) for l in open("chunks.jsonl",encoding="utf-8")]
SYM=["√","π","∠","°"]
cc=collections.defaultdict(lambda: collections.Counter()); n=collections.Counter(); sq=collections.Counter(); sqk=collections.Counter()
for c in chunks:
    k=ch(c["id"]); n[k]+=1
    for s in SYM:
        if s in c["text"]: cc[k][s]+=1
    if re.search(r"sqrt|root of",c["text"],re.I): sq[k]+=1
ra=collections.defaultdict(lambda: collections.Counter()); nq=collections.Counter()
for r in rows:
    k=ch(r["question_id"]); nq[k]+=1
    t=r["reference_answer"]
    if "√" in t or re.search(r"sqrt",t,re.I): ra[k]["sqrt"]+=1
    if "π" in t or re.search(r"\bpi\b",t,re.I): ra[k]["pi"]+=1
    if "∠" in t or re.search(r"angle",t,re.I): ra[k]["angle"]+=1
    if "°" in t or re.search(r"degree",t,re.I): ra[k]["deg"]+=1
L=["# Extraction check (CPU only, read-only; nothing fixed)","","## 4a. Symbols per chapter: chunks vs reference answers","",
"Chunk columns = number of chunks containing the symbol. Answer columns = number of reference answers (of 15) that need the symbol (written as symbol or as the word sqrt / pi / angle / degree).","",
"| Ch | chunks | chunks with √ | with π | with ∠ | with ° | answers needing sqrt | pi | angle | degree | flag |","|---|---|---|---|---|---|---|---|---|---|---|"]
flags=[]
for k in range(1,15):
    f=[]
    if ra[k]["sqrt"] and cc[k]["√"]==0: f.append("sqrt in answers, no √ in chunks")
    if ra[k]["pi"] and cc[k]["π"]==0: f.append("pi in answers, no π in chunks")
    if ra[k]["deg"] and cc[k]["°"]==0: f.append("degrees in answers, no ° in chunks")
    if ra[k]["angle"] and cc[k]["∠"]==0: f.append("angle in answers, no ∠ in chunks")
    if f: flags.append((k,f))
    L.append(f"| {k} | {n[k]} | {cc[k]['√']} | {cc[k]['π']} | {cc[k]['∠']} | {cc[k]['°']} | {ra[k]['sqrt']} | {ra[k]['pi']} | {ra[k]['angle']} | {ra[k]['deg']} | {'; '.join(f)} |")
L+=["","Chapters flagged (symbol needed by the answers but absent from every chunk of that chapter): "+(", ".join(f"Ch{k} ({'; '.join(f)})" for k,f in flags) or "none"),
 f"Total chunks: {len(chunks)}; with √ anywhere: {sum(1 for c in chunks if '√' in c['text'])}; with π: {sum(1 for c in chunks if 'π' in c['text'])}; with ∠: {sum(1 for c in chunks if '∠' in c['text'])}; with °: {sum(1 for c in chunks if '°' in c['text'])}.",""]
# 4b
pats=[("bare digit pair right after '=' or 'is' (possible lost fraction or root, e.g. '= 1 3')",r"(?:=|is|are)\s*-?\d{1,3} \d{1,3}(?![\d.\w/%^-])(?!\s*[-,]\s*\d)"),
      ("trig/size word followed by 'a number then a single letter' (e.g. 'AD = 3 a')",r"=\s*\d\s+[a-z](?!\w)"),
      ("'tan/sin/cos A = ' with bare digits",r"(?:tan|sin|cos|cot|sec|cosec)\s*\(?[A-Za-z+ \-)]*=\s*\d+(?: \d+)?(?!\s*degrees)")]
L+=["## 4b. Question texts that look like dropped symbols (for you to check against the printed book; none fixed)","",
"The question texts use ASCII conventions (the words 'degrees' and 'sqrt', no symbol characters at all: 0 of 210 contain √, π, ∠ or °), so a missing square root appears as a bare number. Three leads lists follow. They are leads, not findings.","",
"### (i) Question text patterns","","| Question | pattern | matched | context |","|---|---|---|---|"]
hits=0
for r in rows:
    q=r["question"]
    for name,p in pats:
        for m in re.finditer(p,q):
            s0=max(0,m.start()-50); L.append(f"| {r['question_id']} | {name} | {m.group()} | …{q[s0:m.end()+50].replace('|','/')}… |"); hits+=1
L+=["","### (ii) Reference answer contains a square root but the question never says sqrt/root/surd (a root may have been lost from the question)","","| Question | key | question (start) |","|---|---|---|"]
for r in rows:
    k=r["reference_answer"]; q=r["question"]
    if re.search(r"sqrt|√",k,re.I) and not re.search(r"sqrt|root|√|surd|irrational",q,re.I):
        L.append(f"| {r['question_id']} | {k[:70].replace('|','/')} | {q[:130].replace('|','/')} |"); hits+=1
L+=["","### (iii) Reference answer contains pi but the question never says pi/22/7/3.14","","| Question | key | question (start) |","|---|---|---|"]
for r in rows:
    k=r["reference_answer"]; q=r["question"]
    if re.search(r"pi|π",k,re.I) and not re.search(r"pi|π|22\s*/\s*7|3\.14",q,re.I):
        L.append(f"| {r['question_id']} | {k[:70].replace('|','/')} | {q[:130].replace('|','/')} |"); hits+=1
L+=["",f"Total leads: {hits}.",""]
# symbols present in questions at all
qs=collections.Counter()
for r in rows:
    for s in SYM:
        if s in r["question"]: qs[s]+=1
L.append("Symbols present in the 210 question texts: "+", ".join(f"{s}: {qs[s]}" for s in SYM)+". Questions containing the words 'root' or 'sqrt': "+str(sum(1 for r in rows if re.search(r'sqrt|root',r['question'],re.I)))+".")
open("extraction_check.md","w",encoding="utf-8").write("\n".join(L))
print("\n".join(L[:30])); print("leads",hits)
