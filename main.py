from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
import sqlite3
import json
from datetime import datetime
from logic import evaluate_provider, SkillLevel

app = FastAPI(title="SPQES API", description="Service Provider Quality Evaluation System")

DATABASE_URL = "spqes.db"

def get_db():
    conn = sqlite3.connect(DATABASE_URL)
    conn.row_factory = sqlite3.Row
    return conn

class SkillLevelEnum(str, Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"

class ProviderEvaluationRequest(BaseModel):
    provider_name: str = Field(..., min_length=1, max_length=255)
    provider_email: str = Field(..., pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    years_experience: int = Field(..., ge=0)
    completed_projects: int = Field(..., ge=0)
    skill_level: SkillLevelEnum
    client_rating: float = Field(..., ge=1.0, le=5.0)
    profile_completeness: int = Field(..., ge=0, le=100)

class EvaluationResponse(BaseModel):
    evaluation_id: int
    provider_id: int
    quality_score: float
    quality_category: str
    score_breakdown: dict
    explanations: dict
    evaluated_at: str

class EvaluationSummary(BaseModel):
    evaluation_id: int
    provider_name: str
    provider_email: str
    quality_score: float
    quality_category: str
    evaluated_at: str

@app.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_service_provider(request: ProviderEvaluationRequest):
    db = sqlite3.connect(DATABASE_URL, check_same_thread=False)
    db.row_factory = sqlite3.Row
    try:
        cursor = db.cursor()
        cursor.execute("SELECT id FROM providers WHERE email = ?", (request.provider_email,))
        provider_row = cursor.fetchone()

        if provider_row:
            provider_id = provider_row["id"]
        else:
            cursor.execute(
                "INSERT INTO providers (name, email) VALUES (?, ?)",
                (request.provider_name, request.provider_email)
            )
            provider_id = cursor.lastrowid

        result = evaluate_provider(
            request.years_experience,
            request.completed_projects,
            request.skill_level.value,
            request.client_rating,
            request.profile_completeness
        )

        cursor.execute(
            """
            INSERT INTO evaluations
            (provider_id, years_experience, completed_projects, skill_level,
             client_rating, profile_completeness, quality_score, quality_category)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                provider_id,
                request.years_experience,
                request.completed_projects,
                request.skill_level.value,
                request.client_rating,
                request.profile_completeness,
                result["quality_score"],
                result["quality_category"]
            )
        )
        evaluation_id = cursor.lastrowid

        nosql_doc = {
            "evaluation_id": evaluation_id,
            "provider_id": provider_id,
            "input_data": {
                "years_experience": request.years_experience,
                "completed_projects": request.completed_projects,
                "skill_level": request.skill_level.value,
                "client_rating": request.client_rating,
                "profile_completeness": request.profile_completeness
            },
            "results": result,
            "evaluated_at": datetime.now().isoformat()
        }

        print("NoSQL Document:", json.dumps(nosql_doc, indent=2))

        db.commit()

        return EvaluationResponse(
            evaluation_id=evaluation_id,
            provider_id=provider_id,
            quality_score=result["quality_score"],
            quality_category=result["quality_category"],
            score_breakdown=result["score_breakdown"],
            explanations=result["explanations"],
            evaluated_at=datetime.now().isoformat()
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")
    finally:
        db.close()

@app.get("/evaluations", response_model=List[EvaluationSummary])
async def get_evaluations(
    provider_email: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    db = sqlite3.connect(DATABASE_URL)
    db.row_factory = sqlite3.Row
    try:
        cursor = db.cursor()

        query = """
            SELECT e.id, p.name, p.email, e.quality_score, e.quality_category, e.evaluated_at
            FROM evaluations e
            JOIN providers p ON e.provider_id = p.id
            WHERE 1=1
        """
        params = []

        if provider_email:
            query += " AND p.email = ?"
            params.append(provider_email)

        if category:
            query += " AND e.quality_category = ?"
            params.append(category)

        query += " ORDER BY e.evaluated_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        cursor.execute(query, params)
        rows = cursor.fetchall()

        return [
            EvaluationSummary(
                evaluation_id=row["id"],
                provider_name=row["name"],
                provider_email=row["email"],
                quality_score=row["quality_score"],
                quality_category=row["quality_category"],
                evaluated_at=row["evaluated_at"]
            )
            for row in rows
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch evaluations: {str(e)}")
    finally:
        db.close()

@app.on_event("startup")
async def startup_event():
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='providers'"
    )
    if not cursor.fetchone():
        with open("sql_schema.sql", "r") as f:
            conn.executescript(f.read())
    conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8001)
