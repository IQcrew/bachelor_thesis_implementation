import json,collections,random
from load import *
res={}
for p in ['cjson','rtdrive']:
    a=ans(p); T=a['tests']; C=a['tags']
    H=json.load(open(f'examples/history/{p}.history.json'))['commits']
    if p=='rtdrive':
        c=collections.Counter()
        for h in H:
            t=C.get(h['sha'])
            if t is None: continue
            c[(h['generated']['kind'], 'nofunc' if t.no_functional_change else 'tags' if t.tags else 'empty_notnofunc')]+=1
        print(p,'generator kind vs stored label',dict(c))
    w=lambda t:{**{x:1.0 for x in t.tags},**{x:0.5 for x in t.slight}}
    Tw={k:w(v) for k,v in T.items()}
    pct=[];zero=0;n=0;emptychg=0;pass_zero=[]
    for h in H:
        t=C.get(h['sha']); 
        if t is None: continue
        failed={r['test'] for r in h['runs'] if r['outcome']!='passed'}
        failed&=set(Tw)
        if p=='rtdrive' and h['generated']['kind']!='bug': continue
        if not failed: continue
        cw=w(t); n+=1
        if not cw: emptychg+=1
        def ov(k): return sum(min(cw[x],Tw[k][x]) for x in cw if x in Tw[k])
        scores={k:ov(k) for k in Tw}
        for f in failed:
            s=scores[f]
            # percentile: share of passing tests with score strictly lower + half ties
            others=[v for k,v in scores.items() if k not in failed]
            lo=sum(v<s for v in others); eq=sum(v==s for v in others)
            pct.append((lo+eq/2)/len(others))
        if all(scores[f]==0 for f in failed): zero+=1
    print(p,'failing commits',n,'empty change tags',emptychg,'all failing tests zero overlap',zero,round(zero/n,2),'mean percentile of failing tests (1=top)',round(sum(pct)/len(pct),3))
