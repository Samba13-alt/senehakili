"""
SƐ̀NƐHAKILI — Plant Disease Prediction Facade
Integrates Computer Vision Engine (PlantVisionEngine) with Smart Alert Engine.
"""

from .ml_engine import PlantVisionEngine


def predict_disease(crop_type: str, image=None) -> dict:
    """
    Facade function for plant disease diagnosis.
    Leverages Computer Vision & Feature Extraction in PlantVisionEngine.
    """
    return PlantVisionEngine.analyze_leaf_image(image, crop_type)
