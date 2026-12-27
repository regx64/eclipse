#!/usr/bin/env python3
"""한 줄에 이어 쓴 if 가 다음 줄의 elif, else 를 삼키는 곳을 찾는다. 있으면 실패(1)."""
import re,glob,os,sys
bad=0
for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__),'../game/src/*.gd'))):
    L=open(f).read().split('\n')
    for i,l in enumerate(L):
        s=re.sub(r'"[^"]*"','""',l).strip(); ind=len(l)-len(l.lstrip('\t'))
        if not re.match(r'(if|elif|else|for|while)\b.*:',s) or not re.search(r'[:;]\s*if\s[^:]*:',s): continue
        n=next((j for j in range(i+1,len(L)) if L[j].strip() and not L[j].strip().startswith('#')),None)
        if n and len(L[n])-len(L[n].lstrip('\t'))==ind and re.match(r'(elif|else)\b',L[n].strip()): bad+=1; print(f'{os.path.basename(f)}:{i+1} 의 안쪽 if 가 {n+1}행을 삼킨다')
print('삼켜진 줄',bad); sys.exit(bad>0)
