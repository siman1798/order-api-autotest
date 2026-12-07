"""Small demo order API. This app is the system under test, not production code."""
import os
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.db import connect, init_db


class OrderRequest(BaseModel):
    user_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    quantity: int = Field(ge=1, le=5)


class Product(BaseModel):
    id: int
    name: str
    price_cents: int
    stock: int


class Order(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    total_cents: int
    status: Literal['PENDING', 'PAID', 'CANCELLED']


def create_app(db_path: str | Path | None = None) -> FastAPI:
    db_path = Path(db_path or os.getenv('APP_DB', 'data/orders.db'))
    init_db(db_path)
    api = FastAPI(title='Order API Automation Testing Demo', version='1.0.0')
    api.state.db_path = db_path

    @api.get('/health')
    def health():
        return {'status': 'ok'}

    @api.get('/api/v1/products', response_model=list[Product])
    def list_products():
        with connect(db_path) as db:
            rows = db.execute('SELECT * FROM products ORDER BY id').fetchall()
            return [dict(row) for row in rows]

    @api.get('/api/v1/products/{product_id}', response_model=Product)
    def get_product(product_id: int):
        with connect(db_path) as db:
            row = db.execute('SELECT * FROM products WHERE id=?', (product_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail='Product not found')
        return dict(row)

    @api.post('/api/v1/orders', status_code=201, response_model=Order)
    def create_order(payload: OrderRequest):
        with connect(db_path) as db:
            # Atomic stock deduction prevents overselling under concurrent requests.
            changed = db.execute(
                'UPDATE products SET stock=stock-? WHERE id=? AND stock>=?',
                (payload.quantity, payload.product_id, payload.quantity),
            )
            if changed.rowcount != 1:
                exists = db.execute(
                    'SELECT id FROM products WHERE id=?', (payload.product_id,)
                ).fetchone()
                if exists is None:
                    raise HTTPException(status_code=404, detail='Product not found')
                raise HTTPException(status_code=409, detail='Insufficient stock')
            product = db.execute(
                'SELECT price_cents FROM products WHERE id=?', (payload.product_id,)
            ).fetchone()
            cursor = db.execute(
                'INSERT INTO orders (user_id, product_id, quantity, total_cents, status) '
                'VALUES (?, ?, ?, ?, ?)',
                (payload.user_id, payload.product_id, payload.quantity,
                 product['price_cents'] * payload.quantity, 'PENDING'),
            )
            row = db.execute('SELECT * FROM orders WHERE id=?', (cursor.lastrowid,)).fetchone()
            return dict(row)

    @api.get('/api/v1/orders/{order_id}', response_model=Order)
    def get_order(order_id: int):
        with connect(db_path) as db:
            row = db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail='Order not found')
        return dict(row)

    @api.post('/api/v1/orders/{order_id}/pay', response_model=Order)
    def pay_order(order_id: int):
        with connect(db_path) as db:
            row = db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail='Order not found')
            if row['status'] != 'PENDING':
                raise HTTPException(status_code=409, detail='Only pending orders can be paid')
            db.execute('UPDATE orders SET status=? WHERE id=?', ('PAID', order_id))
            row = db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
            return dict(row)

    @api.post('/api/v1/orders/{order_id}/cancel', response_model=Order)
    def cancel_order(order_id: int):
        with connect(db_path) as db:
            row = db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail='Order not found')
            if row['status'] != 'PENDING':
                raise HTTPException(status_code=409, detail='Only pending orders can be cancelled')
            db.execute('UPDATE orders SET status=? WHERE id=?', ('CANCELLED', order_id))
            db.execute(
                'UPDATE products SET stock=stock+? WHERE id=?',
                (row['quantity'], row['product_id']),
            )
            row = db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
            return dict(row)

    return api


app = create_app()
