import time
import random
from app_optimized import create_app, store

def random_name(prefix, i):
    return f"{prefix}_{i}"

def run_benchmark(n=5000):
    # generate some products and customers
    products = [random_name('P', i) for i in range(10)]
    customers = [random_name('C', i) for i in range(50)]

    # ingestion benchmark (direct store.create)
    t0 = time.perf_counter()
    for i in range(n):
        data = {
            'product': random.choice(products),
            'customer': random.choice(customers),
            'amount': round(random.uniform(1, 1000), 2),
            'timestamp': ''
        }
        store.create(data)
    t1 = time.perf_counter()
    total_ingest = t1 - t0

    # analytics benchmark using Flask test client (simulates HTTP)
    app = create_app()
    client = app.test_client()

    t0 = time.perf_counter()
    r = client.get('/analytics/sales-per-product')
    assert r.status_code == 200
    t1 = time.perf_counter()
    sales_time = t1 - t0

    t0 = time.perf_counter()
    r = client.get('/analytics/top-customers?limit=10')
    assert r.status_code == 200
    t1 = time.perf_counter()
    top_time = t1 - t0

    t0 = time.perf_counter()
    r = client.get('/analytics/filtered-transactions?min_amount=100&max_amount=500')
    assert r.status_code == 200
    t1 = time.perf_counter()
    filtered_time = t1 - t0

    print("Benchmark results")
    print("-----------------")
    print(f"Created {n} transactions in {total_ingest:.4f}s ({total_ingest/n:.6f}s per tx)")
    print(f"sales-per-product endpoint: {sales_time:.6f}s")
    print(f"top-customers endpoint: {top_time:.6f}s")
    print(f"filtered-transactions endpoint: {filtered_time:.6f}s")

if __name__ == '__main__':
    run_benchmark(5000)
