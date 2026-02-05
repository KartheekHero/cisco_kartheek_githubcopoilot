from app_optimized import create_app, store

import pytest

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c

def test_totals_and_top_customers(client):
    # create transactions
    txs = [
        {'product':'A','customer':'Alice','amount':100},
        {'product':'A','customer':'Bob','amount':200},
        {'product':'B','customer':'Alice','amount':300},
    ]
    ids = []
    for d in txs:
        r = client.post('/transactions', json=d)
        assert r.status_code == 201
        ids.append(r.get_json()['id'])

    r = client.get('/analytics/sales-per-product')
    per = r.get_json()
    assert float(per['A']) == 300.0
    assert float(per['B']) == 300.0

    r = client.get('/analytics/top-customers?limit=2')
    top = r.get_json()
    assert top[0]['customer'] == 'Alice' and top[0]['total'] == 400.0
    assert top[1]['customer'] == 'Bob' and top[1]['total'] == 200.0

    # filtered by amount range
    r = client.get('/analytics/filtered-transactions?min_amount=150')
    arr = r.get_json()
    assert len(arr) == 2

    # cleanup
    for tid in ids:
        client.delete(f'/transactions/{tid}')
