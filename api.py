from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import json
from lead_scoring_model import LeadScoringModel, Lead, LeadScore
import uvicorn


app = FastAPI(
    title="Tophawks Lead Scoring API",
    description="Intelligent AI-powered lead scoring system",
    version="1.0.0"
)

model = LeadScoringModel()
model.train()


class LeadInput(BaseModel):
    lead_id: str
    company_name: str
    industry: str
    company_size: str
    website_traffic: int
    pricing_page_visits: int
    time_on_pricing_page: float
    days_since_last_activity: int
    engagement_velocity: float
    feature_adoption_depth: int
    growth_rate: float


class LeadScoreOutput(BaseModel):
    lead_id: str
    company_name: str
    score: int
    tier: str
    key_signals: Dict
    recommendation: str


class BatchScoreRequest(BaseModel):
    leads: List[LeadInput]


class BatchScoreResponse(BaseModel):
    timestamp: str
    total_leads: int
    leads: List[LeadScoreOutput]


@app.get("/", tags=["Health"])
async def root():
    return {
        "status": "online",
        "service": "Tophawks Lead Scoring API",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_ready": model.model is not None
    }


@app.post("/score-lead", response_model=LeadScoreOutput, tags=["Scoring"])
async def score_single_lead(lead: LeadInput):
    """Score a single lead"""
    try:
        lead_obj = Lead(
            lead_id=lead.lead_id,
            company_name=lead.company_name,
            industry=lead.industry,
            company_size=lead.company_size,
            website_traffic=lead.website_traffic,
            pricing_page_visits=lead.pricing_page_visits,
            time_on_pricing_page=lead.time_on_pricing_page,
            days_since_last_activity=lead.days_since_last_activity,
            engagement_velocity=lead.engagement_velocity,
            feature_adoption_depth=lead.feature_adoption_depth,
            growth_rate=lead.growth_rate
        )
        
        score = model.score_lead(lead_obj)
        
        return LeadScoreOutput(
            lead_id=score.lead_id,
            company_name=score.company_name,
            score=score.score,
            tier=score.tier,
            key_signals=score.key_signals,
            recommendation=score.recommendation
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/score-batch", response_model=BatchScoreResponse, tags=["Scoring"])
async def score_batch_leads(request: BatchScoreRequest):
    """Score multiple leads in batch"""
    try:
        leads = [
            Lead(
                lead_id=lead.lead_id,
                company_name=lead.company_name,
                industry=lead.industry,
                company_size=lead.company_size,
                website_traffic=lead.website_traffic,
                pricing_page_visits=lead.pricing_page_visits,
                time_on_pricing_page=lead.time_on_pricing_page,
                days_since_last_activity=lead.days_since_last_activity,
                engagement_velocity=lead.engagement_velocity,
                feature_adoption_depth=lead.feature_adoption_depth,
                growth_rate=lead.growth_rate
            )
            for lead in request.leads
        ]
        
        scores = model.score_batch(leads)
        
        return BatchScoreResponse(
            timestamp=datetime.now().isoformat(),
            total_leads=len(scores),
            leads=[
                LeadScoreOutput(
                    lead_id=score.lead_id,
                    company_name=score.company_name,
                    score=score.score,
                    tier=score.tier,
                    key_signals=score.key_signals,
                    recommendation=score.recommendation
                )
                for score in scores
            ]
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/model-info", tags=["Model"])
async def model_info():
    """Get model information and feature importance"""
    if model.model is None:
        raise HTTPException(status_code=503, detail="Model not trained")
    
    return {
        "model_type": "Random Forest Classifier",
        "status": "ready",
        "features": model.feature_names,
        "tiers": {
            "HIGH": "Score >= 70 - Immediate follow-up",
            "MEDIUM": "Score 45-69 - Nurture campaign",
            "LOW": "Score < 45 - Long-term list"
        },
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    print("Starting Tophawks Lead Scoring API...")
    print("Open http://localhost:8000/docs for interactive API documentation")
    uvicorn.run(app, host="0.0.0.0", port=8000)
