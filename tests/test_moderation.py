import io
from PIL import Image
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app

client = TestClient(app)

def test_unsupported_media_type():
    response = client.post(
        "/v1/moderate/image",
        files={"image": ("test.txt", b"hello world", "text/plain")}
    )
    assert response.status_code == 415
    data = response.json()
    assert data["detail"]["error"] == "unsupported_media_type"

def test_empty_file():
    response = client.post(
        "/v1/moderate/image",
        files={"image": ("empty.jpg", b"", "image/jpeg")}
    )
    assert response.status_code == 400
    data = response.json()
    assert data["detail"]["error"] == "empty_file"

def test_invalid_image_content():
    response = client.post(
        "/v1/moderate/image",
        files={"image": ("corrupt.jpg", b"not an image", "image/jpeg")}
    )
    assert response.status_code == 400
    data = response.json()
    assert data["detail"]["error"] == "invalid_image"

@patch("app.api.routes.moderation.predict_image")
def test_valid_image_moderation(mock_predict):
    mock_predict.return_value = {"label": "neutral"}
    
    # Create a small valid JPEG in memory
    buf = io.BytesIO()
    img = Image.new("RGB", (10, 10), color="white")
    img.save(buf, format="JPEG")
    buf.seek(0)
    
    response = client.post(
        "/v1/moderate/image",
        files={"image": ("sample.jpg", buf.getvalue(), "image/jpeg")}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["result"]["label"] == "neutral"
    assert "request_id" in data
