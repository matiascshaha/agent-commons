"""Money is kept as whole cents. This is the one place that turns cents into text."""


def format_cents(cents: int) -> str:
    return f"${cents // 100}.{cents % 100:02d}"
