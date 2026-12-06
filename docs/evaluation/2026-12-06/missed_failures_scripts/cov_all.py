"""Per base version (parent of a generated mutation commit): which functions of cJSON.c / cJSON_Utils.c each test enters.
python cov_all.py K I   -> o/covall_I.json   {base_key: {parent, fns:{file:[[start,end,id,name]]}, tests:{test_id:[ids]}}}"""
import json, os, re, shutil, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
R = 'C:/Users/tobol/Desktop/skola/bakalarka/bachelor_thesis_implementation/examples/cjson'
SP = 'C:/Users/tobol/AppData/Local/Temp/claude/s/119209363435/scratchpad'
K, I = int(sys.argv[1]), int(sys.argv[2])
hist = json.load(open('C:/Users/tobol/Desktop/skola/bakalarka/bachelor_thesis_implementation/examples/history/cjson.history.json', encoding='utf-8'))['commits']
gen = [x for x in hist if x.get('generated') and 'file' in x['generated']]


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True)


def key_of(parent):
    parts = [sh('git', '-C', R, 'rev-parse', f'{parent}:{p}').stdout.strip() for p in ('cJSON.c', 'cJSON_Utils.c', 'tests')]
    return '_'.join(x[:10] for x in parts)


bases = {}
for x in gen:
    p = x['generated']['after']
    bases.setdefault(key_of(p), p)
keys = sorted(bases)
mine = keys[I::K]
FN_RE = re.compile(r'^\s*(?:static|CJSON_PUBLIC|CJSON_CDECL|[A-Za-z_]).*\)\s*$')
out = {}
for key in mine:
    parent = bases[key]
    W = f'{SP}/ca/{key}'
    if os.path.exists(W):
        shutil.rmtree(W)
    os.makedirs(W)
    subprocess.run(f'git -C {R} archive {parent} | tar -x -C {W}', shell=True)
    fns, nid = {}, 0
    for fname in ('cJSON.c', 'cJSON_Utils.c'):
        p = f'{W}/{fname}'
        if not os.path.exists(p):
            continue
        src = open(p, encoding='utf-8', errors='replace').read().split('\n')
        lst = []
        i = 0
        while i < len(src):
            if src[i].rstrip() == '{' and i > 0 and FN_RE.match(src[i - 1]) and not src[i - 1].startswith(' '):
                j = i
                while j < len(src) and src[j].rstrip() != '}':
                    j += 1
                name = re.sub(r'\s+', ' ', src[i - 1].strip())[:60]
                lst.append([i + 1, j + 1, nid, name])
                src[i] = '{ cov_fn[%d]=1;' % nid
                nid += 1
                i = j
            i += 1
        src[0] = 'extern char cov_fn[]; ' + src[0]
        open(p, 'w', encoding='utf-8').write('\n'.join(src))
        fns[fname] = lst
    up = f'{W}/tests/unity/src/unity.c'
    u = open(up, encoding='utf-8').read()
    head = 'void UnityDefaultTestRun(UnityTestFunction Func, const char* FuncName, const int FuncLineNum)\n{'
    if head not in u:
        print(key, 'no unity head', flush=True)
        continue
    pre = ('#include <stdio.h>\n#include <string.h>\nchar cov_fn[8192];\n'
           'static void cov_print(const char* n) { int i; printf("COV %s ", n); for (i = 0; i < 8192; i++) if (cov_fn[i]) printf("%d,", i); printf(";\\n"); fflush(stdout); }\n')
    u = u.replace(head, pre + head + '\n    memset(cov_fn, 0, sizeof cov_fn);', 1)
    u = u.replace('        Func();\n    }', '        Func();\n    }\n    cov_print(FuncName);', 1)
    assert 'cov_print(FuncName)' in u
    open(up, 'w', encoding='utf-8').write(u)
    inc = ['-w', '-std=gnu99', '-I' + W, '-I' + W + '/tests', '-I' + W + '/tests/unity/src']
    files = [f for f in sorted(glob.glob(f'{W}/tests/*.c'))
             if os.path.basename(f)[:-2] not in ('unity_setup', 'common') and 'RUN_TEST' in open(f, encoding='utf-8', errors='replace').read()]

    def one(tf):
        b = os.path.basename(tf)[:-2]
        exe = f'{W}/t_{b}.exe'
        libs = [W + '/cJSON.c', W + '/tests/unity/src/unity.c'] + ([W + '/cJSON_Utils.c'] if os.path.exists(W + '/cJSON_Utils.c') else [])
        c = None
        for L in (libs, libs[1:]):
            for extra in ([W + '/tests/unity_setup.c'], []):
                c = sh('gcc', *inc, '-o', exe, tf, *L, *extra)
                if not c.returncode:
                    break
            if not c.returncode:
                break
        if c.returncode:
            return b, None
        try:
            o = subprocess.run([exe], cwd=W + '/tests', capture_output=True, text=True, timeout=20).stdout
        except subprocess.TimeoutExpired as e:
            o = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or '')
        return b, o

    tests = {}
    with ThreadPoolExecutor(4) as ex:
        for b, o in ex.map(one, files):
            if o is None:
                continue
            for n, ids in re.findall(r'COV (\S+) ([\d,]*);', o):
                tests[f'tests/{b}.c::{n}'] = [int(v) for v in ids.split(',') if v]
    out[key] = dict(parent=parent, fns=fns, tests=tests)
    print(key, len(fns.get('cJSON.c', [])), len(tests), flush=True)
    json.dump(out, open(f'{SP}/o/covall_{I}.json', 'w'))
    shutil.rmtree(W, ignore_errors=True)
