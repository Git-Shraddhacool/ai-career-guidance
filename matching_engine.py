# matching_engine.py
import numpy as np

def calculate_similarity(user_profile, career_profiles, top_n=5):
    """
    Compare user traits with career profiles and return top N matches
    Handles missing traits by assuming 0 score
    """
    results = []
    all_traits = set(user_profile.keys())
    for traits in career_profiles.values():
        all_traits.update(traits.keys())

    for career, traits in career_profiles.items():
        career_vector = np.array([traits.get(t, 0) for t in all_traits])
        user_vector = np.array([user_profile.get(t, 0) for t in all_traits])
        if np.linalg.norm(user_vector) == 0 or np.linalg.norm(career_vector) == 0:
            score = 0
        else:
            score = np.dot(user_vector, career_vector) / (np.linalg.norm(user_vector)*np.linalg.norm(career_vector))
        results.append((career, round(score*100,2)))

    results.sort(key=lambda x: x[1], reverse=True)
    return results[:top_n]
