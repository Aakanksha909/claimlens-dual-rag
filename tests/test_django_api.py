"""These integration tests run in the CI environment with Django installed."""
import os
import pytest

django=pytest.importorskip('django')
pytest.importorskip('rest_framework')
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
django.setup()
from django.test import Client

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('CLAIMLENS_RUNTIME',str(tmp_path)); monkeypatch.setenv('CLAIMLENS_MODE','offline')
    c=Client(enforce_csrf_checks=True,HTTP_HOST='localhost'); assert c.get('/').status_code==200
    c.defaults['HTTP_X_CSRFTOKEN']=c.cookies['csrftoken'].value
    return c


def test_review_api(client):
    q=client.get('/api/claims/'); assert q.status_code==200 and len(q.json())==12
    cid=q.json()[0]['id']; r=client.post('/api/sessions/',{'claim_id':cid},content_type='application/json'); assert r.status_code==200,r.content
    sid=r.json()['session_id']; r=client.post('/api/ask/',{'claim_id':cid,'session_id':sid,'question':'Which required documents are missing?'},content_type='application/json'); assert r.status_code==200,r.content; assert r.json()['route']==['policy','claims']
    assert client.delete('/api/sessions/'+sid+'/').status_code==200


def test_csrf(client):
    r=client.post('/api/sessions/',{'claim_id':'CLM-2026-0001'},content_type='application/json',HTTP_X_CSRFTOKEN=''); assert r.status_code==403


def test_invalid_input(client): assert client.post('/api/ask/',{},content_type='application/json').status_code==400


def test_isolation(client):
    cid='CLM-2026-0001'; sid=client.post('/api/sessions/',{'claim_id':cid},content_type='application/json').json()['session_id']; other=Client(enforce_csrf_checks=True,HTTP_HOST='localhost'); other.get('/'); token=other.cookies['csrftoken'].value
    r=other.post('/api/ask/',{'claim_id':cid,'session_id':sid,'question':'Review'},content_type='application/json',HTTP_X_CSRFTOKEN=token); assert r.status_code==400
