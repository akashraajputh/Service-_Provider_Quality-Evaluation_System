# SPQES API Design

## Overview
The SPQES API provides RESTful endpoints for evaluating service providers and retrieving evaluation history. It uses JSON for request/response bodies and follows REST conventions.

## Base URL
```
https://api.spqes.com/v1
```

## Authentication
- API Key authentication via `X-API-Key` header
- Rate limiting: 100 requests per minute per API key

## Endpoints

### POST /evaluate
Submit provider data for quality evaluation.

**Request Body:**
```json
{
  "provider_name": "John Doe",
  "provider_email": "john.doe@example.com",
  "years_experience": 5,
  "completed_projects": 20,
  "skill_level": "Advanced",
  "client_rating": 4.5,
  "profile_completeness": 90
}
```

**Response (200 OK):**
```json
{
  "evaluation_id": 123,
  "provider_id": 456,
  "quality_score": 85.5,
  "quality_category": "High",
  "score_breakdown": {
    "experience_score": 25.0,
    "projects_score": 20.0,
    "skill_score": 20.0,
    "rating_score": 18.0,
    "completeness_score": 9.0
  },
  "explanations": {
    "experience": "5 years experience: Scored 25/25 (100% of max)",
    "projects": "20 completed projects: Scored 20/25 (80% of max)",
    "skill": "Advanced skill level: Scored 20/20",
    "rating": "4.5 client rating: Scored 18/20 (90% of max)",
    "completeness": "90% profile completeness: Scored 9/10"
  },
  "evaluated_at": "2023-12-01T10:30:00Z"
}
```

**Error Responses:**
- 400 Bad Request: Invalid input data
- 422 Unprocessable Entity: Validation errors with field details
- 500 Internal Server Error: Server-side processing error

### GET /evaluations
Fetch evaluation history with optional filtering and pagination.

**Query Parameters:**
- `provider_email` (optional): Filter by provider email
- `category` (optional): Filter by quality category (Low/Medium/High)
- `limit` (optional, default 50): Number of results per page (max 100)
- `offset` (optional, default 0): Pagination offset

**Example Request:**
```
GET /evaluations?category=High&limit=10
```

**Response (200 OK):**
```json
[
  {
    "evaluation_id": 123,
    "provider_name": "Akash Kumar",
    "provider_email": "Akash.doe@example.com",
    "quality_score": 85.5,
    "quality_category": "High",
    "evaluated_at": "2023-12-01T10:30:00Z"
  },
  {
    "evaluation_id": 124,
    "provider_name": "Jane Smith",
    "provider_email": "jane.smith@example.com",
    "quality_score": 92.0,
    "quality_category": "High",
    "evaluated_at": "2023-12-01T09:15:00Z"
  }
]
```

**Error Responses:**
- 400 Bad Request: Invalid query parameters
- 500 Internal Server Error: Database query error

## Data Models

### ProviderEvaluationRequest
```typescript
{
  provider_name: string (1-255 chars)
  provider_email: string (valid email format)
  years_experience: integer (>= 0)
  completed_projects: integer (>= 0)
  skill_level: "Beginner" | "Intermediate" | "Advanced"
  client_rating: number (1.0-5.0)
  profile_completeness: integer (0-100)
}
```

### EvaluationResponse
```typescript
{
  evaluation_id: integer
  provider_id: integer
  quality_score: number
  quality_category: "Low" | "Medium" | "High"
  score_breakdown: {
    experience_score: number
    projects_score: number
    skill_score: number
    rating_score: number
    completeness_score: number
  }
  explanations: {
    experience: string
    projects: string
    skill: string
    rating: string
    completeness: string
  }
  evaluated_at: string (ISO 8601 datetime)
}
```

## Rate Limiting
- 100 requests per minute per API key
- Headers in response: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`

## Versioning
- API version specified in URL path (`/v1/`)
- Breaking changes will increment version number

## Content Types
- Request: `application/json`
- Response: `application/json`
- Encoding: UTF-8
