import pytest
from app_optimized import create_app, store

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c

def test_crud_and_analytics(client):
    # create 2 transactions
    r = client.post('/transactions', json={'product':'Laptop','customer':'Alice','amount':1000})
    assert r.status_code == 201
    t1 = r.get_json()
    r = client.post('/transactions', json={'product':'Phone','customer':'Bob','amount':500})
    assert r.status_code == 201
    t2 = r.get_json()

    # get
    r = client.get(f"/transactions/{t1['id']}")
    assert r.status_code == 200

    # list
    r = client.get('/transactions')
    arr = r.get_json()
    assert len(arr) == 2

    # analytics sales per product
    r = client.get('/analytics/sales-per-product')
    per = r.get_json()
    assert float(per['Laptop']) == 1000.0

    # top customers
    r = client.get('/analytics/top-customers?limit=1')
    top = r.get_json()
    assert top[0]['customer'] == 'Alice'

    # filtered
    r = client.get('/analytics/filtered-transactions?product=Phone')
    arr = r.get_json()
    assert len(arr) == 1

    # update
    r = client.put(f"/transactions/{t2['id']}", json={'amount':600})
    assert r.status_code == 200
    r = client.get('/analytics/sales-per-product')
    per = r.get_json()
    assert float(per['Phone']) == 600.0

    # delete
    r = client.delete(f"/transactions/{t1['id']}")
    assert r.status_code == 204
    r = client.get('/transactions')
    assert len(r.get_json()) == 1
