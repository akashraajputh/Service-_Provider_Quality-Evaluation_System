from typing import Dict, Any
from enum import Enum

class SkillLevel(Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"

class QualityCategory(Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

def calculate_experience_score(years: int) -> float:
    return min(years * 5, 25)

def calculate_projects_score(projects: int) -> float:
    return min(projects, 25)

def calculate_skill_score(skill_level: str) -> float:
    skill_scores = {
        SkillLevel.BEGINNER.value: 5,
        SkillLevel.INTERMEDIATE.value: 10,
        SkillLevel.ADVANCED.value: 20
    }
    return skill_scores.get(skill_level, 0)

def calculate_rating_score(rating: float) -> float:
    return rating * 4

def calculate_completeness_score(completeness: int) -> float:
    return completeness / 10

def determine_category(total_score: float) -> str:
    if total_score < 40:
        return QualityCategory.LOW.value
    elif total_score < 70:
        return QualityCategory.MEDIUM.value
    else:
        return QualityCategory.HIGH.value

def evaluate_provider(
    years_experience: int,
    completed_projects: int,
    skill_level: str,
    client_rating: float,
    profile_completeness: int
) -> Dict[str, Any]:

    experience_score = calculate_experience_score(years_experience)
    projects_score = calculate_projects_score(completed_projects)
    skill_score = calculate_skill_score(skill_level)
    rating_score = calculate_rating_score(client_rating)
    completeness_score = calculate_completeness_score(profile_completeness)

    total_score = (
        experience_score +
        projects_score +
        skill_score +
        rating_score +
        completeness_score
    )

    category = determine_category(total_score)

    breakdown = {
        "experience_score": experience_score,
        "projects_score": projects_score,
        "skill_score": skill_score,
        "rating_score": rating_score,
        "completeness_score": completeness_score
    }

    explanations = {
        "experience": f"{years_experience} years experience: Scored {experience_score}/25 ({experience_score/25*100:.0f}% of max{' (capped at 5 years)' if years_experience > 5 else ''})",
        "projects": f"{completed_projects} completed projects: Scored {projects_score}/25 ({projects_score/25*100:.0f}% of max{' (capped at 25 projects)' if completed_projects > 25 else ''})",
        "skill": f"{skill_level} skill level: Scored {skill_score}/20",
        "rating": f"{client_rating} client rating: Scored {rating_score}/20 ({rating_score/20*100:.0f}% of max)",
        "completeness": f"{profile_completeness}% profile completeness: Scored {completeness_score}/10"
    }

    return {
        "quality_score": round(total_score, 1),
        "quality_category": category,
        "score_breakdown": breakdown,
        "explanations": explanations
    }

if __name__ == "__main__":
    result = evaluate_provider(5, 20, "Advanced", 4.5, 90)
    print("Quality Score:", result["quality_score"])
    print("Category:", result["quality_category"])
    print("Breakdown:", result["score_breakdown"])
