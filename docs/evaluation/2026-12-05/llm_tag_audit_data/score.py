import json,yaml,collections
from load import *
from judge import CH,TE
KEPT=['boundaries_limits','numeric_precision','memory_buffers','indexing_iteration','state_lifecycle','timing','interrupts_callbacks']
DROP=['argument_validation','error_handling','data_transformation','configuration_options','concurrency_ordering']
def cat(p):
    return {t['name']:t['category'] for t in yaml.safe_load(open(f'ws_{p}/data/catalog/tags.yaml'))['tags']}
def group(c,name):
    if name in KEPT: return 'aspect_kept'
    if name in DROP: return 'aspect_dropped'
    return {'area':'area','object':'object','platform':'platform'}[c[name]]
rows=[]
for p in ['cjson','rtdrive']:
    a=ans(p); c=cat(p); s=json.load(open(f'/tmp/audit/sample_{p}.json')); shas=s['fail']+s['pass']
    for i,sha in enumerate(shas):
        t=a['tags'][sha]; cm,cs,nf=CH[p][i]
        rows.append(dict(p=p,kind='change',i=i,fail=i<len(s['fail']),stored_main=[x for x in t.tags if x not in t.slight],stored_slight=list(t.slight),cm=cm,cs=cs,nofunc_true=nf,nofunc_stored=t.no_functional_change,c=c))
    tl=json.load(open(f'/tmp/audit/tests_{p}.json'))
    for i,tid in enumerate(tl):
        t=a['tests'][tid]; cm,cs=TE[p][i]
        rows.append(dict(p=p,kind='test',i=i,fail=None,stored_main=[x for x in t.tags if x not in t.slight],stored_slight=list(t.slight),cm=cm,cs=cs,nofunc_true=None,nofunc_stored=None,c=c))
def score(rs,filt=lambda n,c:True):
    tp=fp=fn=0; mm=0; tpm=0
    for r in rs:
        S={x:'main' for x in r['stored_main']}; S.update({x:'slight' for x in r['stored_slight']})
        C={x:'main' for x in r['cm']}; C.update({x:'slight' for x in r['cs']})
        for x in S:
            if not filt(x,r['c']): continue
            if x in C:
                tp+=1
                if S[x]!=C[x]: mm+=1
            else: fp+=1
        for x in C:
            if filt(x,r['c']) and x not in S: fn+=1
    pr=tp/(tp+fp) if tp+fp else float('nan'); rc=tp/(tp+fn) if tp+fn else float('nan')
    return dict(stored=tp+fp,correct=tp+fn,tp=tp,fp=fp,fn=fn,prec=round(pr,2),rec=round(rc,2),strength_wrong=mm)
if __name__=='__main__':
    for p in ['cjson','rtdrive']:
        for kind in ['change','test']:
            rs=[r for r in rows if r['p']==p and r['kind']==kind]
            print(p,kind,len(rs),'ALL',score(rs))
            for g in ['area','object','platform','aspect_kept','aspect_dropped']:
                print('   ',g,score(rs,lambda n,c,g=g:group(c,n)==g))
    # combined
    for kind in ['change','test']:
        rs=[r for r in rows if r['kind']==kind]
        print('BOTH',kind,'ALL',score(rs))
        for g in ['area','object','platform','aspect_kept','aspect_dropped']:
            print('   ',g,score(rs,lambda n,c,g=g:group(c,n)==g))
    # per item exact
    for p in ['cjson','rtdrive']:
        for kind in ['change','test']:
            rs=[r for r in rows if r['p']==p and r['kind']==kind]
            ex=sum(set(r['stored_main']+r['stored_slight'])==set(r['cm']+r['cs']) for r in rs)
            noover=sum(set(r['stored_main']+r['stored_slight'])>=set(r['cm']) for r in rs)
            print(p,kind,'exact set',ex,'/',len(rs),' all correct-main present',noover,' avg stored',round(sum(len(r['stored_main'])+len(r['stored_slight']) for r in rs)/len(rs),1),' avg correct',round(sum(len(r['cm'])+len(r['cs']) for r in rs)/len(rs),1))
    # nofunc
    for p in ['cjson','rtdrive']:
        rs=[r for r in rows if r['p']==p and r['kind']=='change']
        c=collections.Counter((r['nofunc_true'],r['nofunc_stored']) for r in rs)
        print(p,'nofunc (truth,stored)',dict(c))
        print('  failing changes called nofunc:',sum(1 for r in rs if r['fail'] and r['nofunc_stored']), 'of',sum(r['fail'] for r in rs),'| truth nofunc among failing',sum(1 for r in rs if r['fail'] and r['nofunc_true']))
    # aspects per tag
    cnt=collections.defaultdict(lambda:[0,0,0])
    for r in rows:
        S=set(r['stored_main']+r['stored_slight']); C=set(r['cm']+r['cs'])
        for a in KEPT+DROP:
            if a in S and a in C: cnt[a][0]+=1
            elif a in S: cnt[a][1]+=1
            elif a in C: cnt[a][2]+=1
    print({k:v for k,v in cnt.items()})
