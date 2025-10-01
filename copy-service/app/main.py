from fastapi import FastAPI 
from pydantic import BaseModel 
from typing import List 
 
app = FastAPI(title="Copy Service", version="1.0.0") 
 
class CopyRequest(BaseModel): 
    product_description: str 
    tone: str = "professional" 
    platform: str = "facebook" 
    variations_count: int = 3 
 
class CopyResponse(BaseModel): 
    headlines: List[str] 
    descriptions: List[str] 
    ctas: List[str] 
    service_version: str = "1.0" 
 
@app.post("/generate-copy", response_model=CopyResponse) 
async def generate_copy(request: CopyRequest): 
    headlines = [ 
        f"Transform Your Business with {request.product_description}", 
        f"Revolutionary {request.product_description} Solution", 
        f"Boost Results with Our {request.product_description} Platform" 
    ] 
 
    descriptions = [ 
        f"Experience the premium {request.product_description} solution trusted by industry leaders.", 
        f"Our advanced {request.product_description} platform will transform your workflow." 
    ] 
 
    ctas = ["Learn More", "Sign Up Now", "Get Started"] 
 
    return CopyResponse( 
        headlines=headlines[:request.variations_count], 
        descriptions=descriptions[:request.variations_count], 
        ctas=ctas[:request.variations_count], 
        service_version="1.0" 
    ) 
 
@app.get("/health") 
async def health_check(): 
    return {"status": "healthy", "service": "copy-service"} 
 
@app.get("/") 
async def root(): 
    return {"message": "Copy Service is running"} 
