from flask import Flask, request, jsonify, abort
from models import Transaction
from typing import Dict, Set
from collections import defaultdict
import threading

class SalesStore:
    def __init__(self):
        self._lock = threading.Lock()
        self.transactions: Dict[int, Transaction] = {}
        self.product_index: Dict[str, Set[int]] = defaultdict(set)
        self.customer_index: Dict[str, Set[int]] = defaultdict(set)
        self.product_totals: Dict[str, float] = defaultdict(float)
        self.customer_totals: Dict[str, float] = defaultdict(float)
        self._next_id = 1

    def create(self, data):
        with self._lock:
            tid = self._next_id
            self._next_id += 1
            tx = Transaction(id=tid, product=data['product'], customer=data['customer'], amount=float(data['amount']), timestamp=data.get('timestamp') or '')
            self.transactions[tid] = tx
            self.product_index[tx.product].add(tid)
            self.customer_index[tx.customer].add(tid)
            self.product_totals[tx.product] += tx.amount
            self.customer_totals[tx.customer] += tx.amount
            return tx

    def get(self, tid):
        return self.transactions.get(tid)

    def list_all(self, filters=None):
        if not filters:
            return list(self.transactions.values())
        # try indexed filtering
        ids = None
        if 'product' in filters:
            ids = set(self.product_index.get(filters['product'], set()))
        if 'customer' in filters:
            cset = set(self.customer_index.get(filters['customer'], set()))
            ids = cset if ids is None else ids & cset
        results = []
        for i, tx in self.transactions.items():
            if ids is not None and i not in ids:
                continue
            if 'min_amount' in filters and tx.amount < float(filters['min_amount']):
                continue
            if 'max_amount' in filters and tx.amount > float(filters['max_amount']):
                continue
            results.append(tx)
        return results

    def update(self, tid, data):
        with self._lock:
            tx = self.transactions.get(tid)
            if not tx:
                return None
            # update aggregates if amount/customer/product change
            old_amount = tx.amount
            old_product = tx.product
            old_customer = tx.customer
            tx.product = data.get('product', tx.product)
            tx.customer = data.get('customer', tx.customer)
            tx.amount = float(data.get('amount', tx.amount))
            tx.timestamp = data.get('timestamp', tx.timestamp)
            # adjust indexes/totals
            if old_product != tx.product:
                self.product_index[old_product].discard(tid)
                self.product_index[tx.product].add(tid)
                self.product_totals[old_product] -= old_amount
                self.product_totals[tx.product] += tx.amount
            else:
                self.product_totals[tx.product] += (tx.amount - old_amount)
            if old_customer != tx.customer:
                self.customer_index[old_customer].discard(tid)
                self.customer_index[tx.customer].add(tid)
                self.customer_totals[old_customer] -= old_amount
                self.customer_totals[tx.customer] += tx.amount
            else:
                self.customer_totals[tx.customer] += (tx.amount - old_amount)
            return tx

    def delete(self, tid):
        with self._lock:
            tx = self.transactions.pop(tid, None)
            if not tx:
                return False
            self.product_index[tx.product].discard(tid)
            self.customer_index[tx.customer].discard(tid)
            self.product_totals[tx.product] -= tx.amount
            self.customer_totals[tx.customer] -= tx.amount
            return True

store = SalesStore()

def create_app():
    app = Flask(__name__)

    @app.route('/health')
    def health():
        return jsonify({'status':'ok'})

    @app.route('/transactions', methods=['POST'])
    def create_transaction():
        data = request.get_json()
        if not data or 'product' not in data or 'customer' not in data or 'amount' not in data:
            abort(400)
        tx = store.create(data)
        return jsonify(tx.to_dict()), 201

    @app.route('/transactions', methods=['GET'])
    def list_transactions():
        filters = {}
        for k in ('product','customer','min_amount','max_amount'):
            v = request.args.get(k)
            if v is not None:
                filters[k] = v
        txs = store.list_all(filters if filters else None)
        return jsonify([t.to_dict() for t in txs])

    @app.route('/transactions/<int:tid>', methods=['GET'])
    def get_transaction(tid):
        tx = store.get(tid)
        if not tx:
            abort(404)
        return jsonify(tx.to_dict())

    @app.route('/transactions/<int:tid>', methods=['PUT'])
    def update_transaction(tid):
        data = request.get_json()
        if not data:
            abort(400)
        tx = store.update(tid, data)
        if not tx:
            abort(404)
        return jsonify(tx.to_dict())

    @app.route('/transactions/<int:tid>', methods=['DELETE'])
    def delete_transaction(tid):
        ok = store.delete(tid)
        if not ok:
            abort(404)
        return '', 204

    @app.route('/analytics/sales-per-product', methods=['GET'])
    def sales_per_product():
        return jsonify(store.product_totals)

    @app.route('/analytics/top-customers', methods=['GET'])
    def top_customers():
        limit = int(request.args.get('limit') or 5)
        items = sorted(store.customer_totals.items(), key=lambda kv: kv[1], reverse=True)[:limit]
        return jsonify([{'customer':c,'total':t} for c,t in items])

    @app.route('/analytics/filtered-transactions', methods=['GET'])
    def filtered_transactions():
        filters = {}
        for k in ('product','customer','min_amount','max_amount'):
            v = request.args.get(k)
            if v is not None:
                filters[k] = v
        txs = store.list_all(filters if filters else None)
        return jsonify([t.to_dict() for t in txs])

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
