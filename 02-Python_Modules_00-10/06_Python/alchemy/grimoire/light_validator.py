from .light_spellbook import light_spell_allowed_ingredients


def validate_ingredients(ingredients: str) -> str:
    text = ingredients.lower()
    allowed = light_spell_allowed_ingredients()
    if any(ingredient in text for ingredient in allowed):
        return f"{ingredients} - VALID"
    else:
        return f"{ingredients} - INVALID"
