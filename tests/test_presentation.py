"""Presentation tests — the display shapes both frontends consume."""

from __future__ import annotations

from trait_gpt import presentation
from trait_gpt.models import Collection, Token
from trait_gpt.presentation import (
    as_dataframe,
    find_rank,
    find_token,
    rarity_rows,
    stats_rows,
    trait_summary,
)
from trait_gpt.rarity import rank_collection, trait_stats


class TestStatsRows:
    def test_matches_trait_stats_counts(self, pixel_cats: Collection) -> None:
        rows = stats_rows(pixel_cats)
        stats = trait_stats(pixel_cats)
        assert set(rows) == set(stats)
        for trait, expected in stats.items():
            assert [r["value"] for r in rows[trait]] == [e.value for e in expected]
            assert [r["count"] for r in rows[trait]] == [e.count for e in expected]

    def test_frequency_rounded_to_four_decimals(self, rare3: Collection) -> None:
        for rows in stats_rows(rare3).values():
            for row in rows:
                assert row["frequency"] == round(row["frequency"], 4)

    def test_row_keys_stable(self, rare3: Collection) -> None:
        for rows in stats_rows(rare3).values():
            for row in rows:
                assert set(row) == {"value", "count", "frequency"}


class TestRarityRows:
    def test_matches_rank_collection_dicts(self, pixel_cats: Collection) -> None:
        ranks = rank_collection(pixel_cats)
        assert rarity_rows(ranks) == [r.as_dict() for r in ranks]

    def test_top_caps_the_list(self, pixel_cats: Collection) -> None:
        ranks = rank_collection(pixel_cats)
        assert len(rarity_rows(ranks, top=3)) == 3
        assert rarity_rows(ranks, top=3) == [r.as_dict() for r in ranks[:3]]

    def test_top_zero_returns_all(self, pixel_cats: Collection) -> None:
        ranks = rank_collection(pixel_cats)
        assert len(rarity_rows(ranks, top=0)) == len(ranks)


class TestLookups:
    def test_find_token_hit(self, rare3: Collection) -> None:
        token = find_token(rare3, 2)
        assert token is not None
        assert token.token_id == 2

    def test_find_token_miss_returns_none(self, rare3: Collection) -> None:
        assert find_token(rare3, 99) is None

    def test_find_rank_hit(self, rare3: Collection) -> None:
        ranks = rank_collection(rare3)
        row = find_rank(ranks, 1)
        assert row is not None
        assert row.rank == 1

    def test_find_rank_miss_returns_none(self, rare3: Collection) -> None:
        assert find_rank(rank_collection(rare3), 99) is None


class TestTraitSummary:
    def test_joins_traits_in_order(self, token: Token) -> None:
        assert trait_summary(token) == (
            "background=gold · skin=black · eyes=sapphire · accessory=crown"
        )

    def test_no_traits_is_empty_string(self) -> None:
        assert trait_summary(Token(token_id=1)) == ""


class TestDataFrame:
    def test_index_and_traits_column(self, rare3: Collection) -> None:
        df = as_dataframe(rare3)
        assert df.index.name == "Token"
        assert "Traits" in df.columns
        assert len(df) == rare3.n_tokens

    def test_traits_column_matches_trait_summary(self, rare3: Collection) -> None:
        df = as_dataframe(rare3)
        by_id = {t.token_id: t for t in rare3.tokens}
        for token_id, summary in df["Traits"].items():
            assert summary == trait_summary(by_id[token_id])

    def test_reused_ranks_skip_recompute(self, rare3: Collection, monkeypatch) -> None:
        ranks = rank_collection(rare3)

        def _boom(_collection: Collection) -> None:
            raise AssertionError("rank_collection should not run again")

        monkeypatch.setattr(presentation, "rank_collection", _boom)
        df = as_dataframe(rare3, ranks)
        assert len(df) == rare3.n_tokens

    def test_reused_ranks_agree_with_fresh_ranks(self, rare3: Collection) -> None:
        ranks = rank_collection(rare3)
        assert list(as_dataframe(rare3, ranks).index) == list(as_dataframe(rare3).index)
