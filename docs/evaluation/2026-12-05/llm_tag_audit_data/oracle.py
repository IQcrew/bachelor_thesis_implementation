import json
from load import *
from judge import CH
for p in ['cjson','rtdrive']:
    a=ans(p); T=a['tests']; C=a['tags']
    H={h['sha']:h for h in json.load(open(f'examples/history/{p}.history.json'))['commits']}
    s=json.load(open(f'/tmp/audit/sample_{p}.json'))
    w=lambda m,sl:{**{x:1.0 for x in m},**{x:0.5 for x in sl}}
    Tw={k:w([x for x in v.tags if x not in v.slight],v.slight) for k,v in T.items()}
    out={'stored':[], 'judged':[]}
    for i,sha in enumerate(s['fail']):
        h=H[sha]
        if p=='rtdrive' and h['generated']['kind']!='bug': continue
        failed={r['test'] for r in h['runs'] if r['outcome']!='passed'}&set(Tw)
        if not failed: continue
        t=C[sha]; cm,cs,nf=CH[p][i]
        for name,cw in [('stored',w([x for x in t.tags if x not in t.slight],t.slight)),('judged',w(cm,cs))]:
            sc={k:sum(min(cw[x],Tw[k][x]) for x in cw if x in Tw[k]) for k in Tw}
            for f in failed:
                oth=[v for k,v in sc.items() if k not in failed]
                lo=sum(v<sc[f] for v in oth); eq=sum(v==sc[f] for v in oth)
                out[name].append(((lo+eq/2)/len(oth), sc[f]==0))
    for k,v in out.items():
        print(p,k,'failing (change,test) pairs',len(v),'mean pct',round(sum(x for x,_ in v)/len(v),2),'zero overlap',round(sum(z for _,z in v)/len(v),2))
