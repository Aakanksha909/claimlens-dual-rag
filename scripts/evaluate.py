"""Small fixed offline regression suite; not a production accuracy benchmark."""
import argparse
import json
from pathlib import Path
from claimlens.engine import ReviewEngine
from claimlens.retrieval import retrieve, policy_documents, claim_documents

CASES=[
 ('CLM-2026-0001','Which required documents are missing?',['policy','claims'],'incident photos','MOT-STD-01/documents'),
 ('CLM-2026-0003','Was notification late?',['policy','claims'],'60 hours','CLM-2026-0003/incident'),
 ('CLM-2026-0004','Was notification late?',['policy','claims'],'80 hours','MOT-PLUS-02/notification'),
 ('CLM-2026-0002','What is the policy deductible?',['policy'],'₹1,000','MOT-PLUS-02/deductible'),
 ('CLM-2026-0001','What was the repair estimate?',['claims'],'₹2,85,000','CLM-2026-0001/estimate'),
 ('CLM-2026-0006','Which required documents are missing?',['policy','claims'],'police report','CLM-2026-0006/documents'),
 ('CLM-2026-0008','Which required documents are missing?',['policy','claims'],'All listed','CLM-2026-0008/documents'),
 ('CLM-2026-0007','Review claim against policy',['policy','claims'],'is recorded as received','CLM-2026-0007/documents'),
 ('CLM-2026-0001','What are the exclusions?',['policy'],'Mechanical breakdown','MOT-STD-01/exclusions'),
 ('CLM-2026-0002','What towing is covered?',['policy'],'₹3,000','MOT-PLUS-02/roadside'),
 ('CLM-2026-0001','What was the incident location?',['claims'],'Visakhapatnam','CLM-2026-0001/incident'),
 ('CLM-2026-0002','What documents were received?',['claims'],'repair invoice','CLM-2026-0002/documents'),
 ('CLM-2026-0001','Tell me a recipe',[],None,None),
 ('CLM-2026-0001','What towing is covered?',['policy'],None,None),
]
RETRIEVAL=[('policy','deductible excess','deductible'),('policy','notification late hours','notification'),('policy','mechanical breakdown excluded','exclusions'),('policy','required documents missing','documents'),('claims','repair estimate IDV','estimate'),('claims','documents received photos','documents'),('claims','collision incident notification','incident')]


def run():
    engine=ReviewEngine(); results=[]
    for cid,q,paths,needle,source in CASES:
        r=engine.answer(cid,q); text=' '.join(f['text'] for f in r['findings']); evidence={x['id'] for x in r['evidence']}; citations={i for f in r['findings'] for i in f['citations']}
        ok=r['route']==paths and citations<=evidence and (needle.lower() in text.lower() and source in citations if needle else not r['findings'])
        results.append({'type':'answer','claim_id':cid,'question':q,'expected_route':paths,'expected_text':needle,'expected_citation':source,'passed':ok})
    cid='CLM-2026-0001'
    for pipeline,q,kind in RETRIEVAL:
        docs=policy_documents(engine.catalogue.policy(cid)) if pipeline=='policy' else claim_documents(engine.catalogue.claim(cid))
        found,d=retrieve(q,docs,pipeline=pipeline,version='eval')
        results.append({'type':'retrieval','pipeline':pipeline,'question':q,'expected_kind':kind,'returned':[x['kind'] for x in found],'passed':kind in [x['kind'] for x in found]})
    return {'scope':'Fixed synthetic offline regression cases; not real-world accuracy','passed':sum(r['passed'] for r in results),'total':len(results),'cases':results}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--output'); a=p.parse_args(); report=run(); print(f"{report['passed']}/{report['total']} offline checks passed")
    for row in report['cases']:
        if not row['passed']: print('FAIL',row)
    if a.output: Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    raise SystemExit(0 if report['passed']==report['total'] else 1)
