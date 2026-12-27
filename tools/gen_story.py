"""기획서의 대사 개정안을 글자 그대로 game/data/scenes.json 으로 옮긴다. 사용: python3 gen_story.py 기획서.md
장면마다 *기울임* 상황 설명을 기준으로 토막(part)을 나누고, 대사는 {w,t}, 괄호 연출은 {d} 로 둔다."""
import re,json,sys,os
G=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game','data')
def main(path):
    out={}; cur=None; body=open(path,encoding='utf8').read().split('# Eclipse 대사 개정안')[1]
    clean=lambda t:re.sub(r'\*+','',t).replace('\u2060','').strip()
    for l in body.split('\n'):
        l=l.strip()
        m=re.match(r'## (\d+)\. (.+)',l)
        if m: cur=out[m[1]]=dict(title=m[2],parts=[]); continue
        if l.startswith('### ') and cur is not None: cur=out['letter']=dict(title=l[4:],parts=[]); continue
        if cur is None or not l: continue
        P=cur['parts']
        def add(x):
            if not P: P.append(dict(c='',l=[]))
            P[-1]['l'].append(x)
        if m:=re.match(r'(?:\d+\. )?\*\*(은하|성현|진호|덕순|이수|도만|순임|문해)\*\*: (.+)',l): add(dict(w=m[1],t=m[2]))
        elif m:=re.match(r'- \*\*(.+?)\*\*: (.+)',l): add(dict(k=m[1],t=clean(m[2])))
        elif l.startswith('*(') : add(dict(d=clean(l).strip('()')))
        elif l.startswith('>'): t=l[1:].strip(); t and add(dict(t=t))
        elif l.startswith('*'): P.append(dict(c=clean(l),l=[]))
        else: print('안 옮긴 줄:',l)
    json.dump(out,open(G+'/scenes.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    for k,v in out.items(): print(k,v['title'],[(p['c'][:14],len(p['l'])) for p in v['parts']])
    print('대사',sum('w' in x for v in out.values() for p in v['parts'] for x in p['l']))
main(sys.argv[1])
