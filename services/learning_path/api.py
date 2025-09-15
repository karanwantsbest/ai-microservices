"""
Learning Path Suggestion Service API
Provides personalized learning path recommendations using AI
"""
import os
import uuid
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
from .path_generator import LearningPathGenerator
from .knowledge_analyzer import KnowledgeAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Learning Path Suggestion Service",
    description="AI-powered personalized learning path recommendations",
    version="1.0.0"
)

# Initialize services
path_generator = LearningPathGenerator()
knowledge_analyzer = KnowledgeAnalyzer()

class LearningPathRequest(BaseModel):
    topic: str
    current_level: str  # beginner, intermediate, advanced
    learning_goals: List[str]
    time_commitment: Optional[str] = "moderate"  # light, moderate, intensive
    preferred_formats: Optional[List[str]] = ["text", "video", "hands-on"]
    background_knowledge: Optional[List[str]] = []

class LearningPathJSONRequest(BaseModel):
    learning_profile: Dict[str, Any]
    preferences: Optional[Dict[str, Any]] = {}

class LearningStep(BaseModel):
    step_number: int
    title: str
    description: str
    estimated_duration: str
    difficulty_level: str
    resources: List[Dict[str, str]]
    prerequisites: List[str]
    learning_outcomes: List[str]

class LearningPathResponse(BaseModel):
    path_id: str
    topic: str
    total_duration: str
    difficulty_progression: str
    steps: List[LearningStep]
    additional_resources: List[Dict[str, str]]
    assessment_suggestions: List[str]

class PathListResponse(BaseModel):
    paths: List[Dict[str, Any]]
    total_count: int

@app.get("/")
async def root():
    return {
        "service": "Learning Path Suggestion Service",
        "description": "AI-powered personalized learning path recommendations",
        "endpoints": [
            "/health",
            "/suggest-path",
            "/suggest-path-json",
            "/paths",
            "/analyze-knowledge"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "learning-path"}

@app.post("/suggest-path", response_model=LearningPathResponse)
async def suggest_learning_path(request: LearningPathRequest):
    """
    Generate a personalized learning path based on user input
    """
    try:
        logger.info(f"Generating learning path for topic: {request.topic}")
        
        if not request.topic.strip():
            raise HTTPException(status_code=400, detail="Topic cannot be empty")
        
        if not request.learning_goals:
            raise HTTPException(status_code=400, detail="Learning goals cannot be empty")
        
        # Validate current level
        valid_levels = ["beginner", "intermediate", "advanced"]
        if request.current_level.lower() not in valid_levels:
            raise HTTPException(
                status_code=400, 
                detail=f"Current level must be one of: {', '.join(valid_levels)}"
            )
        
        # Generate learning path
        path = await path_generator.generate_path(
            topic=request.topic,
            current_level=request.current_level.lower(),
            learning_goals=request.learning_goals,
            time_commitment=request.time_commitment,
            preferred_formats=request.preferred_formats,
            background_knowledge=request.background_knowledge
        )
        
        logger.info(f"Successfully generated learning path with {len(path['steps'])} steps")
        return path
        
    except Exception as e:
        logger.error(f"Error generating learning path: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Learning path generation failed: {str(e)}")

@app.post("/suggest-path-json", response_model=LearningPathResponse)
async def suggest_learning_path_from_json(request: LearningPathJSONRequest):
    """
    Generate a learning path from a JSON learning profile
    """
    try:
        logger.info("Generating learning path from JSON profile")
        
        profile = request.learning_profile
        preferences = request.preferences or {}
        
        # Extract required fields from profile
        if "topic" not in profile:
            raise HTTPException(status_code=400, detail="Learning profile must include 'topic'")
        
        if "current_level" not in profile:
            raise HTTPException(status_code=400, detail="Learning profile must include 'current_level'")
        
        if "learning_goals" not in profile:
            raise HTTPException(status_code=400, detail="Learning profile must include 'learning_goals'")
        
        # Generate learning path
        path = await path_generator.generate_path_from_profile(
            profile=profile,
            preferences=preferences
        )
        
        logger.info(f"Successfully generated learning path from JSON with {len(path['steps'])} steps")
        return path
        
    except Exception as e:
        logger.error(f"Error generating learning path from JSON: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Learning path generation failed: {str(e)}")

@app.get("/paths", response_model=PathListResponse)
async def list_generated_paths():
    """
    List recently generated learning paths (if stored)
    """
    try:
        paths = await path_generator.get_recent_paths()
        return PathListResponse(
            paths=paths,
            total_count=len(paths)
        )
    except Exception as e:
        logger.error(f"Error listing paths: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list paths: {str(e)}")

@app.post("/analyze-knowledge")
async def analyze_knowledge_gap(
    topic: str,
    current_skills: List[str],
    target_skills: List[str]
):
    """
    Analyze knowledge gaps and suggest focused learning areas
    """
    try:
        logger.info(f"Analyzing knowledge gap for topic: {topic}")
        
        if not topic.strip():
            raise HTTPException(status_code=400, detail="Topic cannot be empty")
        
        analysis = await knowledge_analyzer.analyze_gaps(
            topic=topic,
            current_skills=current_skills,
            target_skills=target_skills
        )
        
        return {
            "topic": topic,
            "analysis": analysis,
            "recommendations": analysis.get("recommendations", [])
        }
        
    except Exception as e:
        logger.error(f"Error analyzing knowledge gap: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Knowledge gap analysis failed: {str(e)}")

@app.get("/topics")
async def get_supported_topics():
    """
    Get list of supported learning topics
    """
    try:
        topics = await path_generator.get_supported_topics()
        return {
            "supported_topics": topics,
            "total_count": len(topics)
        }
    except Exception as e:
        logger.error(f"Error getting supported topics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get supported topics: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8003, reload=True)