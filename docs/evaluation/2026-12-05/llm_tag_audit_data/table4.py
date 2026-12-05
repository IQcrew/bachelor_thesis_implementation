"""Table of the retag4.py answers: precision and recall per project, "no functional change" matches,
tags per change. Run from the repository root."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "src"]
from judge import CH                                        # noqa: E402


def row(name):
    out, both = {}, [0, 0, 0]
    for project in ("cjson", "rtdrive"):
        sample = json.loads((HERE / f"sample_{project}.json").read_text())
        got = json.loads((HERE / f"retag_v_{name}_{project}.json").read_text())
        tp = n = want = flag = nf = main = real = exact = 0
        for i, sha in enumerate(sample["fail"] + sample["pass"]):
            m, s, harmless = CH[project][i]
            tags, right = set(got[sha]["tags"]), set(m + s)
            tp += len(tags & right); n += len(tags); want += len(right); exact += tags == right
            if harmless:
                nf += 1; flag += got[sha]["no_functional_change"] or not tags
            if m:
                real += 1; main += bool(tags & set(m))
        out[project] = dict(p=tp / n, r=tp / want, flag=f"{flag}/{nf}", per=n / 30, main=f"{main}/{real}", exact=exact)
        both = [both[0] + tp, both[1] + n, both[2] + want]
    out["f1"] = 2 * both[0] / (both[1] + both[2])
    return out


if __name__ == "__main__":
    names = sys.argv[1:] or sorted({f.name[8:].rsplit("_", 1)[0] for f in HERE.glob("retag_v_*.json")})
    for name in names:
        x = row(name)
        print(f"{name:5}", " | ".join(f"{p}: P {v['p']:.2f} R {v['r']:.2f} nofunc {v['flag']} tags {v['per']:.2f} main {v['main']} exact {v['exact']}"
                                      for p, v in x.items() if p != "f1"), f"| F1 both {x['f1']:.3f}")
