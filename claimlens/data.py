"""Load the local, fictional policy and claim catalogue."""
import json
from pathlib import Path


def load_catalogue(path=None):
    return json.loads(Path(path or Path(__file__).with_name('data') / 'demo.json').read_text(encoding='utf-8'))


class Catalogue:
    def __init__(self, data=None):
        self.data = data if data is not None else load_catalogue()
        self.claims = {c['id']: c for c in self.data['claims']}
        self.policies = {p['id']: p for p in self.data['policies']}

    def claim(self, claim_id):
        if claim_id not in self.claims:
            raise ValueError('Unknown claim ID')
        return self.claims[claim_id]

    def policy(self, claim_id):
        return self.policies[self.claim(claim_id)['policy_id']]

    def queue(self):
        return [{k: c[k] for k in ('id','policy_id','city','incident_type','estimate_inr','status','incident_at')} for c in self.claims.values()]
