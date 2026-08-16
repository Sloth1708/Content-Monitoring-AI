import os
from functools import lru_cache

import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForImageClassification

MODEL_ID = os.getenv(
    "MODEL_ID",
    "strangerguardhf/nsfw-image-detection",
)

class ContentSafetyModel:
    """
    Production wrapper around the exact inference pipeline in the notebook.

    Notebook-equivalent behavior:
      image -> RGB -> AutoImageProcessor -> model -> logits.argmax -> id2label
    """

    def __init__(self):
        self.processor = AutoImageProcessor.from_pretrained(MODEL_ID)
        self.model = AutoModelForImageClassification.from_pretrained(
            MODEL_ID,
            device_map="auto",
        )
        self.model.eval()
        self.id2label = self.model.config.id2label

    def predict(self, pil_image: Image.Image) -> str:
        image = pil_image.convert("RGB")

        inputs = self.processor(
            images=image,
            return_tensors="pt",
        ).to(self.model.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits

        predicted_id = logits.argmax(-1).item()
        predicted_label = self.id2label[predicted_id]

        return predicted_label

@lru_cache(maxsize=1)
def get_model() -> ContentSafetyModel:
    return ContentSafetyModel()

def predict_image(pil_image: Image.Image) -> dict:
    label = get_model().predict(pil_image)
    return {"label": label}

def get_model_status() -> dict:
    return {
        "id": MODEL_ID,
        "loaded": get_model() is not None,
        "device": str(get_model().model.device),
    }
