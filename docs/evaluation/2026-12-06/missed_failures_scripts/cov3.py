"""function-level coverage of the changed function, per test. python cov3.py K I   (process I of K)"""
import pandas as pd, subprocess, re, os, shutil, json, glob, sys
R = 'C:/Users/tobol/Desktop/skola/bakalarka/bachelor_thesis_implementation/examples/cjson'
SP = 'C:/Users/tobol/AppData/Local/Temp/claude/s/119209363435/scratchpad'
d = pd.read_csv('C:/Users/tobol/AppData/Local/Temp/miss_analysis/misses_cjson.csv')
m = d[~d.duration_over_budget]
K, I = int(sys.argv[1]), int(sys.argv[2])
ALL = [x for x in m.commit.unique()]
if len(sys.argv) > 3 and sys.argv[3] == 'rest':
    ALL = [x for x in ALL if not x.startswith(('110c3074', '7b23f1dd', '4e0e7eda'))]
res = {}


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True)


for sha in ALL[I::K]:
    diff = sh('git', '-C', R, 'show', '-U0', '--format=', sha, '--', 'cJSON.c').stdout
    mm = re.search(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@ (.*)$', diff, re.M)
    if not mm:
        res[sha] = None
        continue
    line = int(mm.group(1))
    W = f'{SP}/cw/{sha[:8]}'
    if os.path.exists(W):
        shutil.rmtree(W)
    os.makedirs(W)
    subprocess.run(f'git -C {R} archive {sha} | tar -x -C {W}', shell=True)
    src = open(f'{W}/cJSON.c', encoding='utf-8', errors='replace').read().split('\n')
    i = line - 1
    while i > 0 and src[i].rstrip() != '{':
        i -= 1
    fn = src[i - 1].strip()
    src[i] = '{ cov_hit_flag=1;'
    src.insert(0, 'extern int cov_hit_flag;')
    open(f'{W}/cJSON.c', 'w', encoding='utf-8').write('\n'.join(src))
    up = f'{W}/tests/unity/src/unity.c'
    u = open(up, encoding='utf-8').read()
    head = 'void UnityDefaultTestRun(UnityTestFunction Func, const char* FuncName, const int FuncLineNum)\n{'
    assert head in u
    body = ('\n    { const char* sk = getenv("COV_SKIP"); if (sk) { char pat[512]; static char big[65536];'
            ' snprintf(pat, sizeof pat, ",%s,", FuncName); snprintf(big, sizeof big, ",%s,", sk);'
            ' if (strstr(big, pat)) return; } }\n'
            '    cov_hit_flag=0; printf("BEG %s\\n",FuncName); fflush(stdout);')
    u = u.replace(head, '#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nint cov_hit_flag;\n' + head + body, 1)
    u = u.replace('        Func();\n    }', '        Func();\n    }\n    printf("COV %s %d\\n",FuncName,cov_hit_flag); fflush(stdout);', 1)
    assert 'COV ' in u
    open(up, 'w', encoding='utf-8').write(u)
    hit = {}
    inc = ['-w', '-std=gnu99', '-I' + W, '-I' + W + '/tests', '-I' + W + '/tests/unity/src']
    for tf in sorted(glob.glob(f'{W}/tests/*.c')):
        b = os.path.basename(tf)[:-2]
        if b in ('unity_setup', 'common') or 'RUN_TEST' not in open(tf, encoding='utf-8', errors='replace').read():
            continue
        exe = f'{W}/t_{b}.exe'
        libs = [W + '/cJSON.c', W + '/tests/unity/src/unity.c']
        if os.path.exists(W + '/cJSON_Utils.c'):
            libs.append(W + '/cJSON_Utils.c')
        U = W + '/tests/unity_setup.c'
        c = None
        for L in (libs, libs[1:]):
            for extra in ([U], []):
                c = sh('gcc', *inc, '-o', exe, tf, *L, *extra)
                if not c.returncode:
                    break
            if not c.returncode:
                break
        if c.returncode:
            print(sha[:8], b, 'COMPILE FAIL', c.stderr[-200:], flush=True)
            continue
        skip = []
        for attempt in range(60):
            env = dict(os.environ, COV_SKIP=','.join(skip))
            try:
                o = subprocess.run([exe], cwd=W + '/tests', capture_output=True, text=True, timeout=8, env=env).stdout
            except subprocess.TimeoutExpired as e:
                o = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or '')
            lines = o.split('\n')
            begs = [l[4:].strip() for l in lines if l.startswith('BEG ')]
            covs = {l.split()[1] for l in lines if l.startswith('COV ')}
            for l in lines:
                if l.startswith('COV '):
                    _, n, f = l.split()
                    hit[f'tests/{b}.c::{n}'] = int(f)
            if begs and begs[-1] not in covs:      # crashed or hung inside this test; count it as executing
                hit[f'tests/{b}.c::{begs[-1]}'] = -1
                skip.append(begs[-1])
                continue
            break
    res[sha] = dict(fn=fn, line=line, hit=hit)
    print(sha[:8], fn[:60], line, len(hit), sum(1 for v in hit.values() if v), flush=True)
    json.dump(res, open(f'{SP}/o/cov3_{I}.json', 'w'))
