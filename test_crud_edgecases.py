import pytest
from app_optimized import create_app, store

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c

def test_create_invalid_missing_fields(client):
    r = client.post('/transactions', json={'product':'X'})
    assert r.status_code == 400

def test_update_nonexistent(client):
    r = client.put('/transactions/9999', json={'amount':100})
    assert r.status_code == 404

def test_delete_nonexistent(client):
    r = client.delete('/transactions/9999')
    assert r.status_code == 404

def test_create_and_update_amount(client):
    # create
    r = client.post('/transactions', json={'product':'Gadget','customer':'U1','amount':200})
    assert r.status_code == 201
    tx = r.get_json()
    tid = tx['id']

    # update amount
    r = client.put(f'/transactions/{tid}', json={'amount':300})
    assert r.status_code == 200
    t = r.get_json()
    assert float(t['amount']) == 300.0

    # cleanup
    r = client.delete(f'/transactions/{tid}')
    assert r.status_code == 204
