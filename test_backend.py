from fastapi.testclient import TestClient

from backend.main import app


def test_health_shape_and_products_endpoint() -> None:
    client = TestClient(app)
    response = client.get('/products')
    assert response.status_code == 200
    assert isinstance(response.json(), list)
