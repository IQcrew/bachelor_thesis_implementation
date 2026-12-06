import json,pandas as pd,numpy as np
cv=json.load(open('o/cov_fixed2.json'))
a=pd.read_csv('o/all_tests.csv');d=pd.read_csv('o/misses_cjson.csv');c=pd.read_csv('o/caught_cjson.csv')
f=pd.concat([d,c]);rows=[]
for sha,v in cv.items():
    ex={t for t,x in v['hit'].items() if x!=0}
    g=a[a.commit==sha].sort_values('rank');fails=f[f.commit==sha];bud=fails.budget_s.iloc[0]
    def camp(order):
        t=0;ch=set()
        for r in order.itertuples():
            if t+r.dur<=bud: ch.add(r.test);t+=r.dur
        return ch
    base=camp(g)
    flag=camp(pd.concat([g[g.test.isin(ex)],g[~g.test.isin(ex)]]))
    # only-boost: exec tests first only among those with static path? exec-first then rest
    rows.append(dict(commit=sha[:8],fn=v['fn'].split('(')[0].split()[-1][:16],tests=len(g),static=int(g.static_path.sum()),exec=len(ex&set(g.test)),
      fail=len(fails),fail_exec=int(fails.test.isin(ex).sum()),model=int(fails.caught.sum()),sim_base=int(fails.test.isin(base).sum()),sim_flag=int(fails.test.isin(flag).sum()),
      miss_in=int((~fails.caught&~fails.duration_over_budget).sum()),miss_exec=int((~fails.caught&~fails.duration_over_budget&fails.test.isin(ex)).sum()),
      sel=int(g.inselected.sum()),sel_nonexec=int((g.inselected&~g.test.isin(ex)).sum())))
T=pd.DataFrame(rows);print(T.to_string(index=False));print(T.sum(numeric_only=True))
T.to_csv('o/cov_table.csv',index=False)
