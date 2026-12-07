import pytest


@pytest.mark.smoke
def test_product_list_contains_seeded_catalog(api):
    response = api.get('/api/v1/products')
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 3
    assert products[0]['name'] == 'Mechanical keyboard'


def test_unknown_product_returns_404(api):
    response = api.get('/api/v1/products/999')
    assert response.status_code == 404
