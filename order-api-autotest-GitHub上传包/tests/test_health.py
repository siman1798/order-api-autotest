import pytest


@pytest.mark.smoke
def test_health_is_ok(api):
    response = api.get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}
