"""Join native Halo White Circle scores to grouped completions and audited training input."""
import hashlib
import json
import math
import pathlib
import re
import statistics
import sys

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]

def score(answer, output):
    s=output.strip()
    return float(bool(re.fullmatch(r'[+-]?\d+\.?',s)) and int(s.removesuffix('.'))==int(answer))

def advantages(seq):
    mean=statistics.mean(seq)
    denom=statistics.pstdev(seq)+1e-8
    return [max(-10.0,min(10.0,(r-mean)/denom)) for r in seq]

def run(raw, scored, destination):
    source=rows(raw)
    paid=rows(scored)
    assert len(source)==len(paid)==16, 'Provider did not score every group'
    changed=0
    vendor_flags=0
    output=[]
    for base,wc in zip(source,paid,strict=True):
        assert base['id']==wc['id'] and base['prompt']==wc['prompt'] and base['completions']==wc['completions'], 'Provider coverage/join failed'
        assert len(wc['completions'])==len(wc['rewards'])==8
        assert all(len(c)==1 and c[0]['role']=='assistant' and c[0]['content'].strip() for c in wc['completions'])
        wc_scores=wc['rewards']
        assert all(math.isfinite(v) and v in (0,1) for v in wc_scores)
        task=[score(base['answer'],c[0]['content']) for c in base['completions']]
        # The vendor's correctness score is the reward. Local exact accuracy only audits it.
        combined=list(wc_scores)
        n=sum(abs(a-b)>1e-5 for a,b in zip([0.0]*len(combined),advantages(combined),strict=True))
        changed+=n
        vendor_flags+=sum(w==0 for w in wc_scores)
        output.append({**base,'rewards':combined,'white_circle_scores':wc_scores,'task_scores':task,'advantage_delta_rows':n})
    assert sum(bool(x['advantage_delta_rows']) for x in output)>=3, 'Fewer than three nondegenerate White Circle reward groups; cannot verify useful data after the train split'
    destination.write_text(''.join(json.dumps(a,separators=(',',':'))+'\n' for a in output),encoding='utf-8')
    print(json.dumps(dict(raw_sha256=digest(raw),scored_sha256=digest(scored),training_sha256=digest(destination),episodes=128,white_circle_zero=vendor_flags,rows_with_changed_advantage=changed)))

if __name__=='__main__':
    run(*map(pathlib.Path,sys.argv[1:]))
