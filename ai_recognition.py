import io
import torch

from PIL import Image
from transformers import AutoImageProcessor, AutoModelForImageClassification


MODEL_NAME = "dima806/garbage_types_image_detection"

classifier = None
processor = None


CATEGORY_MAP = {
    "battery": "Batteries & Special Waste",
    "biological": "Organic",
    "brown-glass": "Glass",
    "green-glass": "Glass",
    "white-glass": "Glass",
    "cardboard": "Paper & Cardboard",
    "paper": "Paper & Cardboard",
    "clothes": "Textiles",
    "shoes": "Textiles",
    "metal": "Metal",
    "plastic": "Plastic",
    "trash": "General Waste"
}


def load_model():
    global classifier, processor

    if classifier is None:
        processor = AutoImageProcessor.from_pretrained(MODEL_NAME)
        classifier = AutoModelForImageClassification.from_pretrained(
            MODEL_NAME
        )
        classifier.eval()

    return classifier


def recognize_waste(image_bytes):
    try:
        model = load_model()

        image = Image.open(
            io.BytesIO(image_bytes)
        ).convert("RGB")

        inputs = processor(images=image, return_tensors="pt")

        with torch.inference_mode():
            outputs = model(**inputs)
            probabilities = torch.softmax(
                outputs.logits, dim=-1
            )[0]

        confidence, predicted_id = torch.max(probabilities, dim=0)

        label = model.config.id2label[predicted_id.item()]
        label = label.lower().replace("_", "-")

        category = CATEGORY_MAP.get(label)

        if category is None:
            return {
                "success": False,
                "error": "This item is not supported yet."
            }

        confidence = round(confidence.item() * 100)

        if confidence < 50:
            return {
                "success": False,
                "error": "The AI is unsure. Please choose the category manually.",
                "prediction": label,
                "confidence": confidence
            }

        return {
            "success": True,
            "category": category,
            "prediction": label,
            "confidence": confidence,
            "needs_confirmation": True
        }

    except Exception as error:
        print("AI recognition error:", error)

        return {
            "success": False,
            "error": "Could not recognize this image. Please try again."
        }