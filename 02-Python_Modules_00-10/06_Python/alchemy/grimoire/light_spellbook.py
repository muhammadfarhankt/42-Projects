def light_spell_allowed_ingredients() -> list[str]:
    return ["earth", "air", "fire", "water"]


def light_spell_record(spell_name: str, ingredients: str) -> str:
    from .light_validator import validate_ingredients
    spell = f"{spell_name} ({validate_ingredients(ingredients)})"
    if "INVALID" in spell:
        return f"Spell rejected: {spell}"
    else:
        return f"Spell recorded: {spell}"
