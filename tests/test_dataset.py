import os
import glob
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_dataset_samples_if_present():
    dataset_dir = os.path.join("media", "nsfw_dataset_v1", "nsfw_dataset_v1")
    if not os.path.exists(dataset_dir):
        pytest.skip("Dataset directory media/nsfw_dataset_v1/nsfw_dataset_v1 not present")

    categories = ["neutral", "drawings", "sexy", "hentai", "porn"]
    found_any = False

    for category in categories:
        cat_dir = os.path.join(dataset_dir, category)
        images = glob.glob(os.path.join(cat_dir, "*.jpg")) + glob.glob(os.path.join(cat_dir, "*.png"))
        if not images:
            continue
        
        found_any = True
        sample_img_path = images[0]
        with open(sample_img_path, "rb") as f:
            files = {"image": (os.path.basename(sample_img_path), f, "image/jpeg")}
            response = client.post("/v1/moderate/image", files=files)
        
        assert response.status_code == 200
        res_json = response.json()
        assert res_json.get("success") is True
        assert "label" in res_json["result"]

    if not found_any:
        pytest.skip("No dataset sample images found in dataset directory")
