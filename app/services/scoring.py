import random
from collections import defaultdict

from app.database.models import Animal


class ScoringService:

    @staticmethod
    def calculate_scores(weights_list: list[dict[str, int]]) -> dict[str, int]:
        scores = defaultdict(int)
        for weights in weights_list:
            for trait_code, value in weights.items():
                scores[trait_code] += value
        return dict(scores)

    @staticmethod
    def choose_animal(
            animals: list[Animal],
            user_scores: dict[str, int],
    ) -> Animal | None:
        if not animals:
            return None

        scored = []
        for animal in animals:
            score = 0
            animal_traits = [rel.trait_code for rel in animal.traits]
            for trait in animal_traits:
                score += user_scores.get(trait, 0)
            if animal_traits:
                score = score / len(animal_traits)
            scored.append((animal, score))

        max_score = max(s for _, s in scored)
        winners = [a for a, s in scored if s == max_score]
        return random.choice(winners)
