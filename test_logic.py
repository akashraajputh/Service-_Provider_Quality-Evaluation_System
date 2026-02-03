from logic import evaluate_provider

# Test cases
test_cases = [
    # Normal case
    (5, 20, "Advanced", 4.5, 90),
    # Minimum values
    (0, 0, "Beginner", 1.0, 0),
    # Maximum values
    (10, 30, "Advanced", 5.0, 100),
    # Boundary values
    (5, 25, "Advanced", 5.0, 100),
    # Edge case: high experience but low others
    (10, 0, "Beginner", 1.0, 0),
]

for i, (exp, proj, skill, rating, comp) in enumerate(test_cases, 1):
    result = evaluate_provider(exp, proj, skill, rating, comp)
    print(f"Test Case {i}: Exp={exp}, Proj={proj}, Skill={skill}, Rating={rating}, Comp={comp}")
    print(f"  Score: {result['quality_score']}, Category: {result['quality_category']}")
    print(f"  Breakdown: {result['score_breakdown']}")
    print()
