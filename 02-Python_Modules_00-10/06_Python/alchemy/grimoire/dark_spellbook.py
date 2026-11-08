from .dark_validator import validate_ingredients


def dark_spell_allowed_ingredients() -> list[str]:
    return ["bats", "frogs", "arsenic", "eyeball"]


def dark_spell_record(spell_name: str, ingredients: str) -> str:
    spell = f"{spell_name} ({validate_ingredients(ingredients)})"
    if "INVALID" in spell:
        return f"Spell rejected: {spell}"
    else:
        return f"Spell recorded: {spell}"
