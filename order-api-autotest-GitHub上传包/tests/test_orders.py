import pytest


def create_order(api, payload):
    response = api.post('/api/v1/orders', json=payload)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.smoke
def test_create_order_and_deduct_stock(api, order_payload):
    order = create_order(api, order_payload)
    assert order['status'] == 'PENDING'
    assert order['total_cents'] == 19900
    response = api.get('/api/v1/products/1')
    assert response.json()['stock'] == 9


@pytest.mark.parametrize('bad_quantity', [0, -1, 6])
def test_invalid_quantity_returns_422(api, order_payload, bad_quantity):
    order_payload['quantity'] = bad_quantity
    response = api.post('/api/v1/orders', json=order_payload)
    assert response.status_code == 422


def test_unknown_product_returns_404(api, order_payload):
    order_payload['product_id'] = 999
    response = api.post('/api/v1/orders', json=order_payload)
    assert response.status_code == 404


def test_pay_then_cancel_is_forbidden(api, order_payload):
    order = create_order(api, order_payload)
    order_id = order['id']
    paid = api.post(f'/api/v1/orders/{order_id}/pay')
    assert paid.status_code == 200
    assert paid.json()['status'] == 'PAID'
    illegal_cancel = api.post(f'/api/v1/orders/{order_id}/cancel')
    assert illegal_cancel.status_code == 409


def test_cancel_restores_stock_in_database(api, order_payload, db_rows):
    order = create_order(api, order_payload)
    response = api.post(f"/api/v1/orders/{order['id']}/cancel")
    assert response.status_code == 200
    assert response.json()['status'] == 'CANCELLED'
    remaining = db_rows('SELECT stock FROM products WHERE id=?', (1,))[0][0]
    assert remaining == 10
