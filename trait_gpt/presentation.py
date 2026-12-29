"""Display shapes for the rarity + stats tables, shared by both frontends.

``cli.py`` and ``app.py`` render the same two tables and look up the same
token/rank rows, but each built them itself: two stats-row shapes, three
token lookups, and the gallery ranked the collection twice per rerun.
This module owns those shapes as plain functions — pandas stays lazy, so
the CLI JSON path still never imports it and everything here is testable
without argparse or Streamlit.
"""

from __future__ import annotations

from typing import Any

from .models import Collection, RarityRank, Token
from .rarity import rank_collection, trait_stats


def stats_rows(collection: Collection) -> dict[str, list[dict[str, Any]]]:
    """Trait -> display rows (value, count, frequency) for the stats tables.

    Frequency is rounded to 4 decimals — the shape the CLI's JSON output
    and the gallery's trait table both consume.
    """
    return {
        trait: [
            {"value": r.value, "count": r.count, "frequency": round(r.frequency, 4)}
            for r in rows
        ]
        for trait, rows in trait_stats(collection).items()
    }


def rarity_rows(ranks: list[RarityRank], top: int = 0) -> list[dict[str, Any]]:
    """Rarity-table rows (rarest first) as plain dicts; ``top`` caps the list."""
    if top > 0:
        ranks = ranks[:top]
    return [r.as_dict() for r in ranks]


def trait_summary(token: Token) -> str:
    """``"background=gold · eyes=sapphire"`` — one line for gallery rows."""
    return " · ".join(f"{k}={v}" for k, v in token.traits.items())


def find_token(collection: Collection, token_id: int) -> Token | None:
    """The token with this id, or None — callers decide what a miss means."""
    return next((t for t in collection.tokens if t.token_id == token_id), None)


def find_rank(ranks: list[RarityRank], token_id: int) -> RarityRank | None:
    """The ranking row for this token, or None."""
    return next((r for r in ranks if r.token_id == token_id), None)


def as_dataframe(collection: Collection, ranks: list[RarityRank] | None = None) -> object:
    """Rarity table as a pandas DataFrame (rarest first) with a Traits column.

    Pass ``ranks`` when the caller already ranked the collection to avoid
    scoring twice. Imported lazily so tests of the pure paths never need pandas.
    """
    import pandas as pd

    if ranks is None:
        ranks = rank_collection(collection)
    df = pd.DataFrame(rarity_rows(ranks))
    df = df.rename(columns={"token_id": "Token", "score": "Rarity score"})
    df = df.set_index("Token")
    by_id = {t.token_id: t for t in collection.tokens}
    df["Traits"] = [trait_summary(by_id[r.token_id]) for r in ranks]
    return df
