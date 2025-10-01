from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import numpy as np
import cv2
import base64
from io import BytesIO
from PIL import Image
from typing import List, Dict

app = FastAPI(title="ML Service", version="1.0.0")

class PredictionRequest(BaseModel):
    image_data: str
    caption: str = ""

class PredictionResponse(BaseModel):
    ctr_prediction: str
    confidence: float
    features: Dict
    recommendations: List[str]

@app.post("/predict-ctr", response_model=PredictionResponse)
async def predict_ctr(request: PredictionRequest):
    try:
        # Decode image
        image_bytes = base64.b64decode(request.image_data)
        image = Image.open(BytesIO(image_bytes))
        image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Simple feature extraction
        gray = cv2.cvtColor(image_cv, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        contrast = gray.std()
        
        # Simple prediction logic
        prediction_score = 0.5  # Base score
        
        # Adjust based on features
        if brightness > 100:
            prediction_score += 0.2
        if contrast > 50:
            prediction_score += 0.2
        if "buy" in request.caption.lower() or "shop" in request.caption.lower():
            prediction_score += 0.1
        
        # Determine CTR prediction
        if prediction_score > 0.7:
            ctr_pred = "High"
            confidence = 0.85
        elif prediction_score > 0.5:
            ctr_pred = "Medium"
            confidence = 0.65
        else:
            ctr_pred = "Low"
            confidence = 0.45
        
        features = {
            "brightness": round(brightness, 1),
            "contrast": round(contrast, 1),
            "caption_length": len(request.caption)
        }
        
        recommendations = [
            "Test different ad creatives for better performance",
            "Consider A/B testing your headlines",
            "Optimize for mobile viewing"
        ]
        
        return PredictionResponse(
            ctr_prediction=ctr_pred,
            confidence=confidence,
            features=features,
            recommendations=recommendations
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ml-service"}

@app.get("/")
async def root():
    return {"message": "ML Service with CTR Prediction"}