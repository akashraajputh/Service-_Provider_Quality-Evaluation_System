# Service Provider Quality Evaluation System (SPQES)

## Overview

The Service Provider Quality Evaluation System (SPQES) is a backend application designed to objectively assess the quality of service providers (e.g., freelancers, contractors) based on key performance indicators. It calculates a quality score out of 100 and categorizes providers as Low, Medium, or High quality. This system helps platforms consistently evaluate providers before presenting them to clients, ensuring transparency and fairness.

The approach combines:
- **Modular Design**: Separates API, logic, and storage layers for maintainability.
- **Explainable AI**: Provides detailed score breakdowns and explanations for each evaluation.
- **Dual Storage**: Uses SQL for structured data and NoSQL for flexible result storage.
- **Robust Validation**: Handles edge cases and invalid inputs gracefully.

## Architecture Diagram

```
[Client] ── HTTP Requests ──> [FastAPI Server]
                                   │
                                   ├── Validation (Pydantic)
                                   │
                                   ├── [Logic Layer]
                                   │   ├── Scoring Functions
                                   │   └── Category Determination
                                   │
                                   ├── [Storage Layer]
                                   │   ├── SQL (SQLite): Provider Data & Inputs
                                   │   └── NoSQL (JSON): Evaluation Results
                                   │
                                   └── [Response] ──> [Client]
```

**Key Components:**
- **API Layer (main.py)**: Handles RESTful endpoints using FastAPI.
- **Logic Layer (logic.py)**: Pure Python functions for scoring calculations.
- **Storage Layer**: SQLite for relational data, JSON files for NoSQL simulation.

## Scoring Logic

The quality score is calculated from five weighted factors, totaling up to 100 points:

| Factor | Max Points | Calculation |
|--------|------------|-------------|
| Years of Experience | 25 | 5 points per year (capped at 5 years) |
| Completed Projects | 25 | 1 point per project (capped at 25) |
| Skill Level | 20 | Beginner: 5, Intermediate: 10, Advanced: 20 |
| Client Rating | 20 | Rating × 4 (e.g., 5.0 → 20) |
| Profile Completeness | 10 | Percentage ÷ 10 (e.g., 100% → 10) |

**Category Determination:**
- Low: 0-39 points
- Medium: 40-69 points
- High: 70-100 points

### Code Example

```python
from logic import evaluate_provider

# Example evaluation
result = evaluate_provider(
    years_experience=5,
    completed_projects=20,
    skill_level="Advanced",
    client_rating=4.5,
    profile_completeness=90
)

print(result)
# Output:
# {
#     "quality_score": 95.0,
#     "quality_category": "High",
#     "score_breakdown": {
#         "experience_score": 25.0,
#         "projects_score": 20.0,
#         "skill_score": 20.0,
#         "rating_score": 18.0,
#         "completeness_score": 9.0
#     },
#     "explanations": {
#         "experience": "5 years experience: Scored 25/25 (100% of max)",
#         "projects": "20 completed projects: Scored 20/25 (80% of max)",
#         "skill": "Advanced skill level: Scored 20/20",
#         "rating": "4.5 client rating: Scored 18/20 (90% of max)",
#         "completeness": "90% profile completeness: Scored 9/10"
#     }
# }
```

## API Endpoints

### POST /evaluate
Submits provider data for evaluation.

**Request Body:**
```json
{
  "provider_name": "Akash Kumar"
  "provider_email": "Akash@example.com",
  "years_experience": 5,
  "completed_projects": 20,
  "skill_level": "Advanced",
  "client_rating": 4.5,
  "profile_completeness": 90
}
```

**Response:**
```json
{
  "evaluation_id": 1,
  "provider_id": 1,
  "quality_score": 95.0,
  "quality_category": "High",
  "score_breakdown": {...},
  "explanations": {...},
  "evaluated_at": "2023-10-01T12:00:00"
}
```

### GET /evaluations
Fetches evaluation history with optional filters.

**Query Parameters:**
- `provider_email` (optional): Filter by email
- `category` (optional): Filter by quality category
- `limit` (default 50): Number of results
- `offset` (default 0): Pagination offset

**Response:**
```json
[
  {
    "evaluation_id": 1,
    "provider_name": "Akash",
    "provider_email": "Akash@example.com",
    "quality_score": 95.0,
    "quality_category": "High",
    "evaluated_at": "2023-10-01T12:00:00"
  }
]
```

## Data Flow

1. **Input Validation**: FastAPI validates request using Pydantic models.
2. **Provider Lookup/Creation**: Check if provider exists in SQL DB; create if not.
3. **Score Calculation**: Logic layer computes score and breakdown.
4. **Storage**:
   - SQL: Store provider data and evaluation inputs.
   - NoSQL: Store detailed results as JSON document.
5. **Response**: Return evaluation result with explanations.

## Setup and Usage

### Prerequisites
- Python 3.8+
- SQLite (built-in with Python)

### Installation
1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd service_provider
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Initialize database:
   ```bash
   python create_db.py
   ```

### Running the Application
```bash
python main.py
```

The API will be available at `http://localhost:8001`. Visit `http://localhost:8001/docs` for interactive Swagger UI.

### Testing
Run unit tests:
```bash
python test_logic.py
```

## Edge Cases and Validation

The system handles various edge cases as documented in `edge_cases.md`:

- **Input Validation**: Rejects invalid data types, out-of-range values, and missing fields.
- **Boundary Values**: Properly caps scores (e.g., experience > 5 years still scores 25).
- **Concurrency**: Uses database transactions to prevent race conditions.
- **Error Handling**: Provides user-friendly error messages with suggestions.

Example: Submitting invalid skill level returns:
```json
{
  "detail": [
    {
      "loc": ["body", "skill_level"],
      "msg": "value is not a valid enumeration member; permitted: 'Beginner', 'Intermediate', 'Advanced'",
      "type": "type_error.enum"
    }
  ]
}
```

## Technology Stack

- **Language**: Python 3.8+
- **Framework**: FastAPI for API development
- **SQL ORM**: Raw SQL with SQLite for simplicity
- **NoSQL**: JSON documents (adaptable to MongoDB)
- **Validation**: Pydantic for request/response models

 
