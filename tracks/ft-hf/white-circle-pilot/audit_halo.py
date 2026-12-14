from pathlib import Path
p=Path('halo/rewards/scorers/whitecircle.py')
s=p.read_text()
target='batch = await client.events.check_many(chunk, external_session_id=session)'
assert s.count(target)==1
line=next(x for x in s.splitlines() if target in x)
indent=line[:len(line)-len(line.lstrip())]
add="""import hashlib as _audit_hashlib
import json as _audit_json
from pathlib import Path as _AuditPath
for _request_event, _result in zip(chunk, batch.results, strict=True):
    _req = _request_event.model_dump(mode="json")
    _verdict = _result.model_dump(mode="json")
    _receipt = {
        "external_session_id": session,
        "event_id": _req.get("event_id"),
        "request_event_sha256": _audit_hashlib.sha256(_audit_json.dumps(_req, sort_keys=True, separators=(",",":"), ensure_ascii=False).encode()).hexdigest(),
        "request_event": _req,
        "result": _verdict,
    }
    with _AuditPath("pilot-output/wc-events.jsonl").open("a", encoding="utf-8") as _audit:
        _audit.write(_audit_json.dumps(_receipt, separators=(",",":"), ensure_ascii=False) + "\\n")"""
s=s.replace(line,line+'\n'+'\n'.join(indent+x if x else '' for x in add.splitlines()))
p.write_text(s)
compile(s,str(p),'exec')
