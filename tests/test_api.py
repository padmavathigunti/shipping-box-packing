
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_empty_package_list():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[],
    )

    assert response.status_code == 200
    assert response.json() == {"total_boxes": 0}


def test_single_package():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[
            {
                "id": 1,
                "width": 10,
                "height": 10,
                "length": 10,
                "weight": 5,
            }
        ],
    )

    assert response.status_code == 200
    assert response.json() == {"total_boxes": 1}


def test_package_too_large():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[
            {
                "id": 1,
                "width": 500,
                "height": 500,
                "length": 500,
                "weight": 100,
            }
        ],
    )

    assert response.status_code == 422
    assert "Package 1" in response.json()["detail"]


def test_invalid_dimensions():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[
            {
                "id": 1,
                "width": -10,
                "height": 10,
                "length": 10,
                "weight": 5,
            }
        ],
    )

    assert response.status_code == 422




def test_duplicate_package_ids():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[
            {
                "id": 1,
                "width": 10,
                "height": 10,
                "length": 10,
                "weight": 5,
            },
            {
                "id": 1,
                "width": 20,
                "height": 20,
                "length": 20,
                "weight": 10,
            },
        ],
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Package IDs must be unique."


def test_negative_weight():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[
            {
                "id": 1,
                "width": 10,
                "height": 10,
                "length": 10,
                "weight": -5,
            }
        ],
    )

    assert response.status_code == 422


def test_missing_required_field():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[
            {
                "id": 1,
                "width": 10,
                "height": 10,
                "weight": 5,
            }
        ],
    )

    assert response.status_code == 422


def test_extra_field_not_allowed():
    response = client.post(
        "/api/v1/packing/calculate",
        json=[
            {
                "id": 1,
                "width": 10,
                "height": 10,
                "length": 10,
                "weight": 5,
                "color": "red",
            }
        ],
    )

    assert response.status_code == 422
