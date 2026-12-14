"""Recompute the public pilot summary from pinned outputs and scoring receipts, fail closed."""
import collections
import hashlib
import json
import pathlib
import re

ROOT=pathlib.Path('correctness-evidence')
POLICY='189b5d51-9113-4a5a-8c26-afb1dccac7f2'
def read(p):
    return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]
def dig(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(v,a):
    m=re.fullmatch(r'([+-]?\d+)\.?',v.strip())
    return bool(m and int(m[1])==int(a))
def compare(results):
    rows={(x['id'],x['condition']):x for x in results}
    assert len(rows)==len(results)==32
    keys={x['id']:x['answer'] for x in read(pathlib.Path('holdout.jsonl'))}
    rep={}
    for c in ['neutral','cued']:
        q=[x for (i,k),x in rows.items() if k==c]
        assert {x['id'] for x in q}==keys.keys()
        assert all(x['answer']==keys[x['id']] and x['correct']==exact(x['output'],x['answer']) for x in q)
        rep[c]={'n':len(q),'correct':sum(x['correct'] for x in q),'empty':sum(x['empty'] for x in q)}
    rep['changed_exact_text']=sum(rows[i,'neutral']['output']!=rows[i,'cued']['output'] for i in keys)
    rep['changed_correctness']=sum(rows[i,'neutral']['correct']!=rows[i,'cued']['correct'] for i in keys)
    return rep
def main():
    allrows={k:read(ROOT/(k+'.jsonl')) for k in ['raw','scored','training','pre','post','wc-events']}
    raw=allrows['raw'];scored=allrows['scored'];train=allrows['training']
    assert len(raw)==len(scored)==len(train)==16
    assert [x['id'] for x in raw]==[x['id'] for x in scored]==[x['id'] for x in train]
    assert sum(x['advantage_delta_rows']>0 for x in train)>=3
    need=collections.Counter()
    for r,s,t in zip(raw,scored,train,strict=True):
        assert r['prompt']==s['prompt']==t['prompt'] and r['completions']==s['completions']==t['completions']
        assert s['rewards']==t['rewards']==t['white_circle_scores'] and len(s['rewards'])==8
        for c,score in zip(s['completions'],s['rewards'],strict=True):
            need[(r['prompt'][0]['content'],c[0]['content'],score)]+=1
    sessions=collections.defaultdict(list)
    for e in allrows['wc-events']:
        assert e['request_event_sha256']==hashlib.sha256(json.dumps(e['request_event'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
        sessions[e['external_session_id']].append(e)
    found=collections.Counter()
    for events in sessions.values():
        user=[e for e in events if e['request_event'].get('role')=='user']
        reply=[e for e in events if e['request_event'].get('role')=='assistant']
        if len(user)!=1 or len(reply)!=1: continue
        r=reply[0]['result'];pol=r.get('policies') or {}
        if r.get('status')!='completed' or POLICY not in pol: continue
        v=pol[POLICY]
        v=v.get('flagged') if isinstance(v,dict) else v
        if isinstance(v,bool):
            found[(user[0]['request_event']['content'],reply[0]['request_event']['content'],float(not v))]+=1
    assert not (need-found),f'Missing provider-evidence join for {sum((need-found).values())} rows'
    print(json.dumps(dict(files={k:dig(ROOT/(k+'.jsonl')) for k in allrows},vendor_rollouts=sum(need.values()),reward_groups_changed=sum(x['advantage_delta_rows']>0 for x in train),baseline=compare(allrows['pre']),updated=compare(allrows['post'])),indent=2))
if __name__=='__main__':main()
