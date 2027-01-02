# trait-gpt tips of the day

> Maintained by `scripts/daily_update.py` (Daily Green automation) — one
> dated, non-empty NFT rarity / AI tip per day, rotated from the pool in
> `scripts/tips_pool.json`. Pause by creating a `.daily-pause` file in the
> repo root, or unload the scheduler job (see README, Daily Green).


## 2026-08-23 — AI/rarity tip: Reservoir tokenIds arrive as strings — sometimes 'contract:tokenId'

The Reservoir v7 API returns tokenId as an int for some contracts and `0xcontract:tokenId` strings for others. trait-gpt's parser splits on the last ':' and coerces to int, with tests pinning both forms. If you parse ERC-721 data from any API, expect the string form and normalize early — a crash halfway through a batch is the alternative.

> `python -c "from trait_gpt.collection import load_collection; c = load_collection(); print(c.n_tokens, 'tokens')"`


## 2026-08-24 — AI/rarity tip: The rarity curve tells you more than the #1 token

A collection with one ultra-rare token and 23 near-identical commons has a different market dynamic than one with a smooth rarity curve. Plot the score distribution, not just the leaderboard: trait-gpt's app shows the full table plus trait-frequency bars, which makes the shape of the collection visible at a glance. Extrapolating from the top-1 alone is how bad flips happen.

> `trait-gpt stats`


## 2026-08-25 — AI/rarity tip: Procedural placeholder art keeps demos legal and offline

Hotlinking real NFT images into a demo repo is both fragile and legally iffy. trait-gpt renders each token's portrait deterministically from its traits (PIL, pure shapes, seeded jitter) — every demo, screenshot, and CI run has images without a single external URL. Artists can swap in real art by pointing the fixture at local files.

> `python -m trait_gpt.cli describe 7 --image-out /tmp/cat7.png`


## 2026-08-26 — AI/rarity tip: Cache images by content hash, not by token id

trait-gpt's remote-image cache keys files by the URL's sha256, so the same image is never downloaded twice and two tokens sharing an image share a cache entry. Keying by token id double-downloads shared art and breaks when a token's metadata changes. If you fetch metadata at all, make the cache key the content address, not the identity.

> `trait-gpt tags 7 --clip --json`


## 2026-08-27 — AI/rarity tip: Zero-shot models need your vocabulary — trait names are not visual attributes

CLIP was trained on natural language about *images*, so 'background=gold' scores poorly as a candidate but 'lustrous gold' and 'metallic' score well. Map trait values to visual adjectives before tagging, or accept tags that describe the art style instead of the metadata. trait-gpt's keyword fallback is exactly that map — and it doubles as a good CLIP candidate list.

> `trait-gpt tags 7`


## 2026-08-28 — AI/rarity tip: Streamlit caching: cache resources once, cache data by input

`@st.cache_resource` reuses the loaded model pipeline across reruns (a 600 MB CLIP load should happen once, not per click); `@st.cache_data` memoizes the rarity DataFrame keyed by its arguments. Failing to split the two makes every interaction in your gallery pay the full model-load cost. trait-gpt's app.py shows the pattern.

> `streamlit run app.py`


## 2026-08-29 — AI/rarity tip: pandas 3 changed defaults — write assertions, not assumptions

Newer pandas majors change copy semantics and value handling in quiet ways. trait-gpt's `as_dataframe` builds the rarity table from explicit dict rows (`pd.DataFrame([...])`) instead of relying on index/column inference, and the CLI JSON path never touches pandas at all. When your analysis layer and display layer disagree, the golden tests catch it.

> `python -m pytest tests/test_rarity.py -q`


## 2026-08-30 — AI/rarity tip: A rarity API should degrade the same way the demo does

trait-gpt's `load_collection` resolves: local file path → fixture; anything else → Reservoir (key required); nothing → bundled fixture. Same function, three behaviors, all documented in the docstring, all covered by tests. When your loader has fallbacks, encode the fallback *order* in code and tests — prose in a README drifts, tests don't.

> `python -c "from trait_gpt.collection import load_collection; print(load_collection().name)"`


## 2026-08-31 — AI/rarity tip: Test the demo path, not just the library

Library tests prove the math; a CLI smoke test proves the product. trait-gpt's suite runs the real entry point in-process (`main([...])`) and asserts on JSON output, unknown-token exits, and the no-argument fixture default — plus a golden check that the bundled fixture's #7 is rank 1 (score 17.0). If the demo breaks, a test fails.

> `trait-gpt rank --json`


## 2026-09-01 — AI/rarity tip: Document the formula in the README and in the code — twice is not enough

trait-gpt's rarity formula lives in `trait_gpt/rarity.py`'s module docstring (with the worked rare3 example), in `docs/` section of the README, and in the golden test's comments. Three places, one formula, zero drift — because the tests would fail if any of them contradicted the implementation. A formula you can't reproduce from the README is a bug waiting to happen.

> `head -40 trait_gpt/rarity.py`


## 2026-09-02 — AI/rarity tip: Pause-able automation beats deletable automation

The Daily Green script respects a `.daily-pause` file or `DAILY_GREEN_PAUSE=1` before doing anything, it is idempotent per day, and it backfills missed days with dated commits — so stopping it is a deliberate, reversible act, not a git surgery. Automations that can only be removed by deleting files get removed by accidents.

> `python scripts/daily_update.py`


## 2026-09-03 — AI/rarity tip: Batch framing matters more than the model choice

A description of '#7: It gazes out with striking sapphire eyes' beats a caption of 'a cat' every single time for rarity use cases — because the value is in *trait grounding*, not generic accuracy. That's why trait-gpt's default describer is the deterministic template path and BLIP is the optional upgrade. Pick your output's information goal before you pick its model.

> `trait-gpt describe 7 && trait-gpt describe 7 --blip`


## 2026-09-04 — AI/rarity tip: Statistical rarity is just N / count — understand it before scoring

The classic trait rarity of a value is `N / count(value)`: a trait value held by 1 of 24 tokens scores 24.0, one held by 12 scores 2.0. Every serious rarity engine (trait-gpt included) starts here. The subtle part is aggregation: mean over traits (trait-count-normalized, what trait-gpt scores) vs plain sum. Two tokens can tie on the mean yet differ wildly on the sum — pick one convention, document it, and never mix the two in one table.

> `trait-gpt rank --json`


## 2026-09-05 — AI/rarity tip: Rarity ≠ value. Never present them as the same thing

A token can be the statistically rarest in a collection and still worthless, because rarity only measures trait *scarcity*, not aesthetic demand or community history. trait-gpt calls its output a rarity score — not a price forecast — and the README says the NFT market has cooled. If you build on top of this, keep the distinction crisp in your UI too.

> `trait-gpt rank --top 3`


## 2026-09-06 — AI/rarity tip: Trait-count normalization stops 'more traits = rarer' bias

A token with 8 traits accumulates a bigger rarity *sum* than an otherwise identical token with 4 — pure bias, not information. Normalizing by trait count (scoring the mean trait rarity, which trait-gpt does) puts every token on the same footing, so a 4-trait token can beat an 8-trait token on merit. Golden test: tokens that tie on the mean must tie on the rank, regardless of their sums.

> `trait-gpt rank --top 5`


## 2026-09-07 — AI/rarity tip: Competition ranking ('1224') is the honest way to rank ties

Olympic-style competition ranking gives tied tokens the same rank and then skips: scores [3.0, 2.25, 2.25, 1.5] rank as 1, 2, 2, 4 — no fake ordering between equals, and the total number of rank-1 tokens is visible. Dense ranking ('1233') and ordinal ranking both misrepresent ties. trait-gpt's `rank_collection` uses competition ranking, and its golden tests pin the 1,1,3 pattern.

> `trait-gpt rank`


## 2026-09-08 — AI/rarity tip: Percentiles need a defined direction — 0.0 is rarest here

Sites differ: some report percentile 99 for the rarest, others 0. trait-gpt defines percentile = 100 * (rank-1) / (N-1) so 0.0 means rarest and 100.0 means most common, and the Streamlit app renders a progress bar as 1.0 - percentile/100 so the rarest token shows a full bar. Document your direction in one sentence; a silent convention flip breaks every downstream comparison.

> `trait-gpt rank --top 1 --json`


## 2026-09-09 — AI/rarity tip: CLIP zero-shot tagging: fixed candidate list beats free-form prompts

Zero-shot image classification scores the image against *your* candidate labels — the output can only be as good as the list. Use a curated, distinct label set ("pixel art", "royal crown", "vaporwave"…), keep labels short and visual, and drop candidates below a confidence floor (trait-gpt keeps score >= top * 0.01). Broad overlapping labels make the model hedge and the tags go mushy.

> `trait-gpt tags 7 --clip`


## 2026-09-10 — AI/rarity tip: Small models on CPU are a feature, not a compromise

CLIP ViT-B/32 zero-shot tags a 384×384 image in well under a second on a laptop CPU once the model is loaded. BLIP-base captions one in a few seconds. For batch jobs, load the pipeline once and reuse it (Streamlit `@st.cache_resource` does exactly this) — pipeline construction is the expensive part, inference is cheap.

> `pip install -r requirements.txt && streamlit run app.py`


## 2026-09-11 — AI/rarity tip: Graceful degradation: model paths must never be hard requirements

A demo that dies when a model can't download is a broken demo. trait-gpt's rule: CLIP missing → keyword tags derived from traits (labeled `keyword`); BLIP missing → template description (labeled `template`). Every result carries a `method` field so the UI can say exactly which path produced it — an honest fallback beats a silent fake.

> `trait-gpt tags 7`


## 2026-09-12 — AI/rarity tip: Golden tests pin the math; mocks pin the plumbing

Rarity formulas deserve golden tests with hand-computed expected values (trait-gpt ships rare3.json: three tokens whose scores 2.25 / 1.5 / 2.25 and ranks 1 / 3 / 1 are verified by hand in the test docstring). Model code deserves mocks — a fake pipeline returning canned scores verifies label selection and thresholding without downloading 600 MB. Keep the suite green with no network.

> `python -m pytest tests/ -q`


## 2026-09-13 — AI/rarity tip: Determinism is a feature: same input, same output, same bytes

trait-gpt's rarity engine is pure math (no randomness), its fixture regenerates byte-identically from a fixed seed, and its procedural token art renders to identical PNG bytes every run — all pinned by tests. When numbers or images shift run-to-run, users can't reproduce your claims. Any randomness you add (art jitter, tie-breaking) needs a documented, fixed seed.

> `python data/fixtures/make_fixture.py`


## 2026-09-14 — AI/rarity tip: A bundled fixture makes the demo work with zero keys and zero network

Real collection APIs need keys; model hubs need bandwidth. trait-gpt ships an offline fixture collection (24 Pixel Cats, 4 traits, procedurally rendered art) so `streamlit run app.py` shows the full rarity → tags → descriptions pipeline with no environment setup. The Reservoir client is a real optional path — the fixture is the guarantee.

> `streamlit run app.py`


## 2026-09-15 — AI/rarity tip: Template descriptions with trait interpolation are grammatically tricky — handle articles

English articles depend on the noun: 'a crown' but 'aviator goggles' and 'no accessory'. A naive 'wearing a {value}' template produces 'wearing a goggles'. trait-gpt's template path keeps a small article map for accessories and falls back to trait-specific sentence templates for everything else. If your templates interpolate nouns, ship an article table and test it (`test_accessory_articles`).

> `trait-gpt describe 7`


## 2026-09-16 — AI/rarity tip: Label which model path ran — in the data, not just the UI

trait-gpt returns `method: clip | keyword` on every tag result and `template | blip` on every description, so logs, JSON exports, and notebooks all know what produced each value. A result without provenance is a claim you can't audit. If you export rarity data, export the method alongside the score.

> `trait-gpt describe 7 --json`


## 2026-09-17 — AI/rarity tip: Reservoir tokenIds arrive as strings — sometimes 'contract:tokenId'

The Reservoir v7 API returns tokenId as an int for some contracts and `0xcontract:tokenId` strings for others. trait-gpt's parser splits on the last ':' and coerces to int, with tests pinning both forms. If you parse ERC-721 data from any API, expect the string form and normalize early — a crash halfway through a batch is the alternative.

> `python -c "from trait_gpt.collection import load_collection; c = load_collection(); print(c.n_tokens, 'tokens')"`


## 2026-09-18 — AI/rarity tip: The rarity curve tells you more than the #1 token

A collection with one ultra-rare token and 23 near-identical commons has a different market dynamic than one with a smooth rarity curve. Plot the score distribution, not just the leaderboard: trait-gpt's app shows the full table plus trait-frequency bars, which makes the shape of the collection visible at a glance. Extrapolating from the top-1 alone is how bad flips happen.

> `trait-gpt stats`


## 2026-09-19 — AI/rarity tip: Procedural placeholder art keeps demos legal and offline

Hotlinking real NFT images into a demo repo is both fragile and legally iffy. trait-gpt renders each token's portrait deterministically from its traits (PIL, pure shapes, seeded jitter) — every demo, screenshot, and CI run has images without a single external URL. Artists can swap in real art by pointing the fixture at local files.

> `python -m trait_gpt.cli describe 7 --image-out /tmp/cat7.png`


## 2026-09-20 — AI/rarity tip: Cache images by content hash, not by token id

trait-gpt's remote-image cache keys files by the URL's sha256, so the same image is never downloaded twice and two tokens sharing an image share a cache entry. Keying by token id double-downloads shared art and breaks when a token's metadata changes. If you fetch metadata at all, make the cache key the content address, not the identity.

> `trait-gpt tags 7 --clip --json`


## 2026-09-21 — AI/rarity tip: Zero-shot models need your vocabulary — trait names are not visual attributes

CLIP was trained on natural language about *images*, so 'background=gold' scores poorly as a candidate but 'lustrous gold' and 'metallic' score well. Map trait values to visual adjectives before tagging, or accept tags that describe the art style instead of the metadata. trait-gpt's keyword fallback is exactly that map — and it doubles as a good CLIP candidate list.

> `trait-gpt tags 7`


## 2026-09-22 — AI/rarity tip: Streamlit caching: cache resources once, cache data by input

`@st.cache_resource` reuses the loaded model pipeline across reruns (a 600 MB CLIP load should happen once, not per click); `@st.cache_data` memoizes the rarity DataFrame keyed by its arguments. Failing to split the two makes every interaction in your gallery pay the full model-load cost. trait-gpt's app.py shows the pattern.

> `streamlit run app.py`


## 2026-09-23 — AI/rarity tip: pandas 3 changed defaults — write assertions, not assumptions

Newer pandas majors change copy semantics and value handling in quiet ways. trait-gpt's `as_dataframe` builds the rarity table from explicit dict rows (`pd.DataFrame([...])`) instead of relying on index/column inference, and the CLI JSON path never touches pandas at all. When your analysis layer and display layer disagree, the golden tests catch it.

> `python -m pytest tests/test_rarity.py -q`


## 2026-09-24 — AI/rarity tip: A rarity API should degrade the same way the demo does

trait-gpt's `load_collection` resolves: local file path → fixture; anything else → Reservoir (key required); nothing → bundled fixture. Same function, three behaviors, all documented in the docstring, all covered by tests. When your loader has fallbacks, encode the fallback *order* in code and tests — prose in a README drifts, tests don't.

> `python -c "from trait_gpt.collection import load_collection; print(load_collection().name)"`


## 2026-09-25 — AI/rarity tip: Test the demo path, not just the library

Library tests prove the math; a CLI smoke test proves the product. trait-gpt's suite runs the real entry point in-process (`main([...])`) and asserts on JSON output, unknown-token exits, and the no-argument fixture default — plus a golden check that the bundled fixture's #7 is rank 1 (score 17.0). If the demo breaks, a test fails.

> `trait-gpt rank --json`


## 2026-09-26 — AI/rarity tip: Document the formula in the README and in the code — twice is not enough

trait-gpt's rarity formula lives in `trait_gpt/rarity.py`'s module docstring (with the worked rare3 example), in `docs/` section of the README, and in the golden test's comments. Three places, one formula, zero drift — because the tests would fail if any of them contradicted the implementation. A formula you can't reproduce from the README is a bug waiting to happen.

> `head -40 trait_gpt/rarity.py`


## 2026-09-27 — AI/rarity tip: Pause-able automation beats deletable automation

The Daily Green script respects a `.daily-pause` file or `DAILY_GREEN_PAUSE=1` before doing anything, it is idempotent per day, and it backfills missed days with dated commits — so stopping it is a deliberate, reversible act, not a git surgery. Automations that can only be removed by deleting files get removed by accidents.

> `python scripts/daily_update.py`


## 2026-09-28 — AI/rarity tip: Batch framing matters more than the model choice

A description of '#7: It gazes out with striking sapphire eyes' beats a caption of 'a cat' every single time for rarity use cases — because the value is in *trait grounding*, not generic accuracy. That's why trait-gpt's default describer is the deterministic template path and BLIP is the optional upgrade. Pick your output's information goal before you pick its model.

> `trait-gpt describe 7 && trait-gpt describe 7 --blip`


## 2026-09-29 — AI/rarity tip: Statistical rarity is just N / count — understand it before scoring

The classic trait rarity of a value is `N / count(value)`: a trait value held by 1 of 24 tokens scores 24.0, one held by 12 scores 2.0. Every serious rarity engine (trait-gpt included) starts here. The subtle part is aggregation: mean over traits (trait-count-normalized, what trait-gpt scores) vs plain sum. Two tokens can tie on the mean yet differ wildly on the sum — pick one convention, document it, and never mix the two in one table.

> `trait-gpt rank --json`


## 2026-09-30 — AI/rarity tip: Rarity ≠ value. Never present them as the same thing

A token can be the statistically rarest in a collection and still worthless, because rarity only measures trait *scarcity*, not aesthetic demand or community history. trait-gpt calls its output a rarity score — not a price forecast — and the README says the NFT market has cooled. If you build on top of this, keep the distinction crisp in your UI too.

> `trait-gpt rank --top 3`


## 2026-10-01 — AI/rarity tip: Trait-count normalization stops 'more traits = rarer' bias

A token with 8 traits accumulates a bigger rarity *sum* than an otherwise identical token with 4 — pure bias, not information. Normalizing by trait count (scoring the mean trait rarity, which trait-gpt does) puts every token on the same footing, so a 4-trait token can beat an 8-trait token on merit. Golden test: tokens that tie on the mean must tie on the rank, regardless of their sums.

> `trait-gpt rank --top 5`


## 2026-10-02 — AI/rarity tip: Competition ranking ('1224') is the honest way to rank ties

Olympic-style competition ranking gives tied tokens the same rank and then skips: scores [3.0, 2.25, 2.25, 1.5] rank as 1, 2, 2, 4 — no fake ordering between equals, and the total number of rank-1 tokens is visible. Dense ranking ('1233') and ordinal ranking both misrepresent ties. trait-gpt's `rank_collection` uses competition ranking, and its golden tests pin the 1,1,3 pattern.

> `trait-gpt rank`


## 2026-10-03 — AI/rarity tip: Percentiles need a defined direction — 0.0 is rarest here

Sites differ: some report percentile 99 for the rarest, others 0. trait-gpt defines percentile = 100 * (rank-1) / (N-1) so 0.0 means rarest and 100.0 means most common, and the Streamlit app renders a progress bar as 1.0 - percentile/100 so the rarest token shows a full bar. Document your direction in one sentence; a silent convention flip breaks every downstream comparison.

> `trait-gpt rank --top 1 --json`


## 2026-10-04 — AI/rarity tip: CLIP zero-shot tagging: fixed candidate list beats free-form prompts

Zero-shot image classification scores the image against *your* candidate labels — the output can only be as good as the list. Use a curated, distinct label set ("pixel art", "royal crown", "vaporwave"…), keep labels short and visual, and drop candidates below a confidence floor (trait-gpt keeps score >= top * 0.01). Broad overlapping labels make the model hedge and the tags go mushy.

> `trait-gpt tags 7 --clip`


## 2026-10-06 — AI/rarity tip: Graceful degradation: model paths must never be hard requirements

A demo that dies when a model can't download is a broken demo. trait-gpt's rule: CLIP missing → keyword tags derived from traits (labeled `keyword`); BLIP missing → template description (labeled `template`). Every result carries a `method` field so the UI can say exactly which path produced it — an honest fallback beats a silent fake.

> `trait-gpt tags 7`


## 2026-10-07 — AI/rarity tip: Golden tests pin the math; mocks pin the plumbing

Rarity formulas deserve golden tests with hand-computed expected values (trait-gpt ships rare3.json: three tokens whose scores 2.25 / 1.5 / 2.25 and ranks 1 / 3 / 1 are verified by hand in the test docstring). Model code deserves mocks — a fake pipeline returning canned scores verifies label selection and thresholding without downloading 600 MB. Keep the suite green with no network.

> `python -m pytest tests/ -q`


## 2026-10-08 — AI/rarity tip: Determinism is a feature: same input, same output, same bytes

trait-gpt's rarity engine is pure math (no randomness), its fixture regenerates byte-identically from a fixed seed, and its procedural token art renders to identical PNG bytes every run — all pinned by tests. When numbers or images shift run-to-run, users can't reproduce your claims. Any randomness you add (art jitter, tie-breaking) needs a documented, fixed seed.

> `python data/fixtures/make_fixture.py`


## 2026-10-09 — AI/rarity tip: A bundled fixture makes the demo work with zero keys and zero network

Real collection APIs need keys; model hubs need bandwidth. trait-gpt ships an offline fixture collection (24 Pixel Cats, 4 traits, procedurally rendered art) so `streamlit run app.py` shows the full rarity → tags → descriptions pipeline with no environment setup. The Reservoir client is a real optional path — the fixture is the guarantee.

> `streamlit run app.py`


## 2026-10-10 — AI/rarity tip: Template descriptions with trait interpolation are grammatically tricky — handle articles

English articles depend on the noun: 'a crown' but 'aviator goggles' and 'no accessory'. A naive 'wearing a {value}' template produces 'wearing a goggles'. trait-gpt's template path keeps a small article map for accessories and falls back to trait-specific sentence templates for everything else. If your templates interpolate nouns, ship an article table and test it (`test_accessory_articles`).

> `trait-gpt describe 7`


## 2026-10-11 — AI/rarity tip: Label which model path ran — in the data, not just the UI

trait-gpt returns `method: clip | keyword` on every tag result and `template | blip` on every description, so logs, JSON exports, and notebooks all know what produced each value. A result without provenance is a claim you can't audit. If you export rarity data, export the method alongside the score.

> `trait-gpt describe 7 --json`


## 2026-10-12 — AI/rarity tip: Reservoir tokenIds arrive as strings — sometimes 'contract:tokenId'

The Reservoir v7 API returns tokenId as an int for some contracts and `0xcontract:tokenId` strings for others. trait-gpt's parser splits on the last ':' and coerces to int, with tests pinning both forms. If you parse ERC-721 data from any API, expect the string form and normalize early — a crash halfway through a batch is the alternative.

> `python -c "from trait_gpt.collection import load_collection; c = load_collection(); print(c.n_tokens, 'tokens')"`


## 2026-10-13 — AI/rarity tip: The rarity curve tells you more than the #1 token

A collection with one ultra-rare token and 23 near-identical commons has a different market dynamic than one with a smooth rarity curve. Plot the score distribution, not just the leaderboard: trait-gpt's app shows the full table plus trait-frequency bars, which makes the shape of the collection visible at a glance. Extrapolating from the top-1 alone is how bad flips happen.

> `trait-gpt stats`


## 2026-10-14 — AI/rarity tip: Procedural placeholder art keeps demos legal and offline

Hotlinking real NFT images into a demo repo is both fragile and legally iffy. trait-gpt renders each token's portrait deterministically from its traits (PIL, pure shapes, seeded jitter) — every demo, screenshot, and CI run has images without a single external URL. Artists can swap in real art by pointing the fixture at local files.

> `python -m trait_gpt.cli describe 7 --image-out /tmp/cat7.png`


## 2026-10-15 — AI/rarity tip: Cache images by content hash, not by token id

trait-gpt's remote-image cache keys files by the URL's sha256, so the same image is never downloaded twice and two tokens sharing an image share a cache entry. Keying by token id double-downloads shared art and breaks when a token's metadata changes. If you fetch metadata at all, make the cache key the content address, not the identity.

> `trait-gpt tags 7 --clip --json`


## 2026-10-16 — AI/rarity tip: Zero-shot models need your vocabulary — trait names are not visual attributes

CLIP was trained on natural language about *images*, so 'background=gold' scores poorly as a candidate but 'lustrous gold' and 'metallic' score well. Map trait values to visual adjectives before tagging, or accept tags that describe the art style instead of the metadata. trait-gpt's keyword fallback is exactly that map — and it doubles as a good CLIP candidate list.

> `trait-gpt tags 7`


## 2026-10-17 — AI/rarity tip: Streamlit caching: cache resources once, cache data by input

`@st.cache_resource` reuses the loaded model pipeline across reruns (a 600 MB CLIP load should happen once, not per click); `@st.cache_data` memoizes the rarity DataFrame keyed by its arguments. Failing to split the two makes every interaction in your gallery pay the full model-load cost. trait-gpt's app.py shows the pattern.

> `streamlit run app.py`


## 2026-10-18 — AI/rarity tip: pandas 3 changed defaults — write assertions, not assumptions

Newer pandas majors change copy semantics and value handling in quiet ways. trait-gpt's `as_dataframe` builds the rarity table from explicit dict rows (`pd.DataFrame([...])`) instead of relying on index/column inference, and the CLI JSON path never touches pandas at all. When your analysis layer and display layer disagree, the golden tests catch it.

> `python -m pytest tests/test_rarity.py -q`


## 2026-10-19 — AI/rarity tip: A rarity API should degrade the same way the demo does

trait-gpt's `load_collection` resolves: local file path → fixture; anything else → Reservoir (key required); nothing → bundled fixture. Same function, three behaviors, all documented in the docstring, all covered by tests. When your loader has fallbacks, encode the fallback *order* in code and tests — prose in a README drifts, tests don't.

> `python -c "from trait_gpt.collection import load_collection; print(load_collection().name)"`


## 2026-10-20 — AI/rarity tip: Test the demo path, not just the library

Library tests prove the math; a CLI smoke test proves the product. trait-gpt's suite runs the real entry point in-process (`main([...])`) and asserts on JSON output, unknown-token exits, and the no-argument fixture default — plus a golden check that the bundled fixture's #7 is rank 1 (score 17.0). If the demo breaks, a test fails.

> `trait-gpt rank --json`


## 2026-10-21 — AI/rarity tip: Document the formula in the README and in the code — twice is not enough

trait-gpt's rarity formula lives in `trait_gpt/rarity.py`'s module docstring (with the worked rare3 example), in `docs/` section of the README, and in the golden test's comments. Three places, one formula, zero drift — because the tests would fail if any of them contradicted the implementation. A formula you can't reproduce from the README is a bug waiting to happen.

> `head -40 trait_gpt/rarity.py`


## 2026-10-22 — AI/rarity tip: Pause-able automation beats deletable automation

The Daily Green script respects a `.daily-pause` file or `DAILY_GREEN_PAUSE=1` before doing anything, it is idempotent per day, and it backfills missed days with dated commits — so stopping it is a deliberate, reversible act, not a git surgery. Automations that can only be removed by deleting files get removed by accidents.

> `python scripts/daily_update.py`


## 2026-10-23 — AI/rarity tip: Batch framing matters more than the model choice

A description of '#7: It gazes out with striking sapphire eyes' beats a caption of 'a cat' every single time for rarity use cases — because the value is in *trait grounding*, not generic accuracy. That's why trait-gpt's default describer is the deterministic template path and BLIP is the optional upgrade. Pick your output's information goal before you pick its model.

> `trait-gpt describe 7 && trait-gpt describe 7 --blip`


## 2026-10-24 — AI/rarity tip: Statistical rarity is just N / count — understand it before scoring

The classic trait rarity of a value is `N / count(value)`: a trait value held by 1 of 24 tokens scores 24.0, one held by 12 scores 2.0. Every serious rarity engine (trait-gpt included) starts here. The subtle part is aggregation: mean over traits (trait-count-normalized, what trait-gpt scores) vs plain sum. Two tokens can tie on the mean yet differ wildly on the sum — pick one convention, document it, and never mix the two in one table.

> `trait-gpt rank --json`


## 2026-10-25 — AI/rarity tip: Rarity ≠ value. Never present them as the same thing

A token can be the statistically rarest in a collection and still worthless, because rarity only measures trait *scarcity*, not aesthetic demand or community history. trait-gpt calls its output a rarity score — not a price forecast — and the README says the NFT market has cooled. If you build on top of this, keep the distinction crisp in your UI too.

> `trait-gpt rank --top 3`


## 2026-10-26 — AI/rarity tip: Trait-count normalization stops 'more traits = rarer' bias

A token with 8 traits accumulates a bigger rarity *sum* than an otherwise identical token with 4 — pure bias, not information. Normalizing by trait count (scoring the mean trait rarity, which trait-gpt does) puts every token on the same footing, so a 4-trait token can beat an 8-trait token on merit. Golden test: tokens that tie on the mean must tie on the rank, regardless of their sums.

> `trait-gpt rank --top 5`


## 2026-10-27 — AI/rarity tip: Competition ranking ('1224') is the honest way to rank ties

Olympic-style competition ranking gives tied tokens the same rank and then skips: scores [3.0, 2.25, 2.25, 1.5] rank as 1, 2, 2, 4 — no fake ordering between equals, and the total number of rank-1 tokens is visible. Dense ranking ('1233') and ordinal ranking both misrepresent ties. trait-gpt's `rank_collection` uses competition ranking, and its golden tests pin the 1,1,3 pattern.

> `trait-gpt rank`


## 2026-10-28 — AI/rarity tip: Percentiles need a defined direction — 0.0 is rarest here

Sites differ: some report percentile 99 for the rarest, others 0. trait-gpt defines percentile = 100 * (rank-1) / (N-1) so 0.0 means rarest and 100.0 means most common, and the Streamlit app renders a progress bar as 1.0 - percentile/100 so the rarest token shows a full bar. Document your direction in one sentence; a silent convention flip breaks every downstream comparison.

> `trait-gpt rank --top 1 --json`


## 2026-10-29 — AI/rarity tip: CLIP zero-shot tagging: fixed candidate list beats free-form prompts

Zero-shot image classification scores the image against *your* candidate labels — the output can only be as good as the list. Use a curated, distinct label set ("pixel art", "royal crown", "vaporwave"…), keep labels short and visual, and drop candidates below a confidence floor (trait-gpt keeps score >= top * 0.01). Broad overlapping labels make the model hedge and the tags go mushy.

> `trait-gpt tags 7 --clip`


## 2026-10-30 — AI/rarity tip: Small models on CPU are a feature, not a compromise

CLIP ViT-B/32 zero-shot tags a 384×384 image in well under a second on a laptop CPU once the model is loaded. BLIP-base captions one in a few seconds. For batch jobs, load the pipeline once and reuse it (Streamlit `@st.cache_resource` does exactly this) — pipeline construction is the expensive part, inference is cheap.

> `pip install -r requirements.txt && streamlit run app.py`


## 2026-10-31 — AI/rarity tip: Graceful degradation: model paths must never be hard requirements

A demo that dies when a model can't download is a broken demo. trait-gpt's rule: CLIP missing → keyword tags derived from traits (labeled `keyword`); BLIP missing → template description (labeled `template`). Every result carries a `method` field so the UI can say exactly which path produced it — an honest fallback beats a silent fake.

> `trait-gpt tags 7`


## 2026-11-01 — AI/rarity tip: Golden tests pin the math; mocks pin the plumbing

Rarity formulas deserve golden tests with hand-computed expected values (trait-gpt ships rare3.json: three tokens whose scores 2.25 / 1.5 / 2.25 and ranks 1 / 3 / 1 are verified by hand in the test docstring). Model code deserves mocks — a fake pipeline returning canned scores verifies label selection and thresholding without downloading 600 MB. Keep the suite green with no network.

> `python -m pytest tests/ -q`


## 2026-11-02 — AI/rarity tip: Determinism is a feature: same input, same output, same bytes

trait-gpt's rarity engine is pure math (no randomness), its fixture regenerates byte-identically from a fixed seed, and its procedural token art renders to identical PNG bytes every run — all pinned by tests. When numbers or images shift run-to-run, users can't reproduce your claims. Any randomness you add (art jitter, tie-breaking) needs a documented, fixed seed.

> `python data/fixtures/make_fixture.py`


## 2026-11-03 — AI/rarity tip: A bundled fixture makes the demo work with zero keys and zero network

Real collection APIs need keys; model hubs need bandwidth. trait-gpt ships an offline fixture collection (24 Pixel Cats, 4 traits, procedurally rendered art) so `streamlit run app.py` shows the full rarity → tags → descriptions pipeline with no environment setup. The Reservoir client is a real optional path — the fixture is the guarantee.

> `streamlit run app.py`


## 2026-11-04 — AI/rarity tip: Template descriptions with trait interpolation are grammatically tricky — handle articles

English articles depend on the noun: 'a crown' but 'aviator goggles' and 'no accessory'. A naive 'wearing a {value}' template produces 'wearing a goggles'. trait-gpt's template path keeps a small article map for accessories and falls back to trait-specific sentence templates for everything else. If your templates interpolate nouns, ship an article table and test it (`test_accessory_articles`).

> `trait-gpt describe 7`


## 2026-11-05 — AI/rarity tip: Label which model path ran — in the data, not just the UI

trait-gpt returns `method: clip | keyword` on every tag result and `template | blip` on every description, so logs, JSON exports, and notebooks all know what produced each value. A result without provenance is a claim you can't audit. If you export rarity data, export the method alongside the score.

> `trait-gpt describe 7 --json`


## 2026-11-06 — AI/rarity tip: Reservoir tokenIds arrive as strings — sometimes 'contract:tokenId'

The Reservoir v7 API returns tokenId as an int for some contracts and `0xcontract:tokenId` strings for others. trait-gpt's parser splits on the last ':' and coerces to int, with tests pinning both forms. If you parse ERC-721 data from any API, expect the string form and normalize early — a crash halfway through a batch is the alternative.

> `python -c "from trait_gpt.collection import load_collection; c = load_collection(); print(c.n_tokens, 'tokens')"`


## 2026-11-07 — AI/rarity tip: The rarity curve tells you more than the #1 token

A collection with one ultra-rare token and 23 near-identical commons has a different market dynamic than one with a smooth rarity curve. Plot the score distribution, not just the leaderboard: trait-gpt's app shows the full table plus trait-frequency bars, which makes the shape of the collection visible at a glance. Extrapolating from the top-1 alone is how bad flips happen.

> `trait-gpt stats`


## 2026-11-08 — AI/rarity tip: Procedural placeholder art keeps demos legal and offline

Hotlinking real NFT images into a demo repo is both fragile and legally iffy. trait-gpt renders each token's portrait deterministically from its traits (PIL, pure shapes, seeded jitter) — every demo, screenshot, and CI run has images without a single external URL. Artists can swap in real art by pointing the fixture at local files.

> `python -m trait_gpt.cli describe 7 --image-out /tmp/cat7.png`


## 2026-11-09 — AI/rarity tip: Cache images by content hash, not by token id

trait-gpt's remote-image cache keys files by the URL's sha256, so the same image is never downloaded twice and two tokens sharing an image share a cache entry. Keying by token id double-downloads shared art and breaks when a token's metadata changes. If you fetch metadata at all, make the cache key the content address, not the identity.

> `trait-gpt tags 7 --clip --json`


## 2026-11-10 — AI/rarity tip: Zero-shot models need your vocabulary — trait names are not visual attributes

CLIP was trained on natural language about *images*, so 'background=gold' scores poorly as a candidate but 'lustrous gold' and 'metallic' score well. Map trait values to visual adjectives before tagging, or accept tags that describe the art style instead of the metadata. trait-gpt's keyword fallback is exactly that map — and it doubles as a good CLIP candidate list.

> `trait-gpt tags 7`


## 2026-11-11 — AI/rarity tip: Streamlit caching: cache resources once, cache data by input

`@st.cache_resource` reuses the loaded model pipeline across reruns (a 600 MB CLIP load should happen once, not per click); `@st.cache_data` memoizes the rarity DataFrame keyed by its arguments. Failing to split the two makes every interaction in your gallery pay the full model-load cost. trait-gpt's app.py shows the pattern.

> `streamlit run app.py`


## 2026-11-12 — AI/rarity tip: pandas 3 changed defaults — write assertions, not assumptions

Newer pandas majors change copy semantics and value handling in quiet ways. trait-gpt's `as_dataframe` builds the rarity table from explicit dict rows (`pd.DataFrame([...])`) instead of relying on index/column inference, and the CLI JSON path never touches pandas at all. When your analysis layer and display layer disagree, the golden tests catch it.

> `python -m pytest tests/test_rarity.py -q`


## 2026-11-13 — AI/rarity tip: A rarity API should degrade the same way the demo does

trait-gpt's `load_collection` resolves: local file path → fixture; anything else → Reservoir (key required); nothing → bundled fixture. Same function, three behaviors, all documented in the docstring, all covered by tests. When your loader has fallbacks, encode the fallback *order* in code and tests — prose in a README drifts, tests don't.

> `python -c "from trait_gpt.collection import load_collection; print(load_collection().name)"`


## 2026-11-14 — AI/rarity tip: Test the demo path, not just the library

Library tests prove the math; a CLI smoke test proves the product. trait-gpt's suite runs the real entry point in-process (`main([...])`) and asserts on JSON output, unknown-token exits, and the no-argument fixture default — plus a golden check that the bundled fixture's #7 is rank 1 (score 17.0). If the demo breaks, a test fails.

> `trait-gpt rank --json`


## 2026-11-15 — AI/rarity tip: Document the formula in the README and in the code — twice is not enough

trait-gpt's rarity formula lives in `trait_gpt/rarity.py`'s module docstring (with the worked rare3 example), in `docs/` section of the README, and in the golden test's comments. Three places, one formula, zero drift — because the tests would fail if any of them contradicted the implementation. A formula you can't reproduce from the README is a bug waiting to happen.

> `head -40 trait_gpt/rarity.py`


## 2026-11-16 — AI/rarity tip: Pause-able automation beats deletable automation

The Daily Green script respects a `.daily-pause` file or `DAILY_GREEN_PAUSE=1` before doing anything, it is idempotent per day, and it backfills missed days with dated commits — so stopping it is a deliberate, reversible act, not a git surgery. Automations that can only be removed by deleting files get removed by accidents.

> `python scripts/daily_update.py`


## 2026-11-17 — AI/rarity tip: Batch framing matters more than the model choice

A description of '#7: It gazes out with striking sapphire eyes' beats a caption of 'a cat' every single time for rarity use cases — because the value is in *trait grounding*, not generic accuracy. That's why trait-gpt's default describer is the deterministic template path and BLIP is the optional upgrade. Pick your output's information goal before you pick its model.

> `trait-gpt describe 7 && trait-gpt describe 7 --blip`


## 2026-11-18 — AI/rarity tip: Statistical rarity is just N / count — understand it before scoring

The classic trait rarity of a value is `N / count(value)`: a trait value held by 1 of 24 tokens scores 24.0, one held by 12 scores 2.0. Every serious rarity engine (trait-gpt included) starts here. The subtle part is aggregation: mean over traits (trait-count-normalized, what trait-gpt scores) vs plain sum. Two tokens can tie on the mean yet differ wildly on the sum — pick one convention, document it, and never mix the two in one table.

> `trait-gpt rank --json`


## 2026-11-19 — AI/rarity tip: Rarity ≠ value. Never present them as the same thing

A token can be the statistically rarest in a collection and still worthless, because rarity only measures trait *scarcity*, not aesthetic demand or community history. trait-gpt calls its output a rarity score — not a price forecast — and the README says the NFT market has cooled. If you build on top of this, keep the distinction crisp in your UI too.

> `trait-gpt rank --top 3`


## 2026-11-20 — AI/rarity tip: Trait-count normalization stops 'more traits = rarer' bias

A token with 8 traits accumulates a bigger rarity *sum* than an otherwise identical token with 4 — pure bias, not information. Normalizing by trait count (scoring the mean trait rarity, which trait-gpt does) puts every token on the same footing, so a 4-trait token can beat an 8-trait token on merit. Golden test: tokens that tie on the mean must tie on the rank, regardless of their sums.

> `trait-gpt rank --top 5`


## 2026-11-21 — AI/rarity tip: Competition ranking ('1224') is the honest way to rank ties

Olympic-style competition ranking gives tied tokens the same rank and then skips: scores [3.0, 2.25, 2.25, 1.5] rank as 1, 2, 2, 4 — no fake ordering between equals, and the total number of rank-1 tokens is visible. Dense ranking ('1233') and ordinal ranking both misrepresent ties. trait-gpt's `rank_collection` uses competition ranking, and its golden tests pin the 1,1,3 pattern.

> `trait-gpt rank`


## 2026-11-22 — AI/rarity tip: Percentiles need a defined direction — 0.0 is rarest here

Sites differ: some report percentile 99 for the rarest, others 0. trait-gpt defines percentile = 100 * (rank-1) / (N-1) so 0.0 means rarest and 100.0 means most common, and the Streamlit app renders a progress bar as 1.0 - percentile/100 so the rarest token shows a full bar. Document your direction in one sentence; a silent convention flip breaks every downstream comparison.

> `trait-gpt rank --top 1 --json`


## 2026-11-23 — AI/rarity tip: CLIP zero-shot tagging: fixed candidate list beats free-form prompts

Zero-shot image classification scores the image against *your* candidate labels — the output can only be as good as the list. Use a curated, distinct label set ("pixel art", "royal crown", "vaporwave"…), keep labels short and visual, and drop candidates below a confidence floor (trait-gpt keeps score >= top * 0.01). Broad overlapping labels make the model hedge and the tags go mushy.

> `trait-gpt tags 7 --clip`


## 2026-11-24 — AI/rarity tip: Small models on CPU are a feature, not a compromise

CLIP ViT-B/32 zero-shot tags a 384×384 image in well under a second on a laptop CPU once the model is loaded. BLIP-base captions one in a few seconds. For batch jobs, load the pipeline once and reuse it (Streamlit `@st.cache_resource` does exactly this) — pipeline construction is the expensive part, inference is cheap.

> `pip install -r requirements.txt && streamlit run app.py`


## 2026-11-25 — AI/rarity tip: Graceful degradation: model paths must never be hard requirements

A demo that dies when a model can't download is a broken demo. trait-gpt's rule: CLIP missing → keyword tags derived from traits (labeled `keyword`); BLIP missing → template description (labeled `template`). Every result carries a `method` field so the UI can say exactly which path produced it — an honest fallback beats a silent fake.

> `trait-gpt tags 7`


## 2026-11-26 — AI/rarity tip: Golden tests pin the math; mocks pin the plumbing

Rarity formulas deserve golden tests with hand-computed expected values (trait-gpt ships rare3.json: three tokens whose scores 2.25 / 1.5 / 2.25 and ranks 1 / 3 / 1 are verified by hand in the test docstring). Model code deserves mocks — a fake pipeline returning canned scores verifies label selection and thresholding without downloading 600 MB. Keep the suite green with no network.

> `python -m pytest tests/ -q`


## 2026-11-27 — AI/rarity tip: Determinism is a feature: same input, same output, same bytes

trait-gpt's rarity engine is pure math (no randomness), its fixture regenerates byte-identically from a fixed seed, and its procedural token art renders to identical PNG bytes every run — all pinned by tests. When numbers or images shift run-to-run, users can't reproduce your claims. Any randomness you add (art jitter, tie-breaking) needs a documented, fixed seed.

> `python data/fixtures/make_fixture.py`


## 2026-11-28 — AI/rarity tip: A bundled fixture makes the demo work with zero keys and zero network

Real collection APIs need keys; model hubs need bandwidth. trait-gpt ships an offline fixture collection (24 Pixel Cats, 4 traits, procedurally rendered art) so `streamlit run app.py` shows the full rarity → tags → descriptions pipeline with no environment setup. The Reservoir client is a real optional path — the fixture is the guarantee.

> `streamlit run app.py`


## 2026-11-29 — AI/rarity tip: Template descriptions with trait interpolation are grammatically tricky — handle articles

English articles depend on the noun: 'a crown' but 'aviator goggles' and 'no accessory'. A naive 'wearing a {value}' template produces 'wearing a goggles'. trait-gpt's template path keeps a small article map for accessories and falls back to trait-specific sentence templates for everything else. If your templates interpolate nouns, ship an article table and test it (`test_accessory_articles`).

> `trait-gpt describe 7`


## 2026-11-30 — AI/rarity tip: Label which model path ran — in the data, not just the UI

trait-gpt returns `method: clip | keyword` on every tag result and `template | blip` on every description, so logs, JSON exports, and notebooks all know what produced each value. A result without provenance is a claim you can't audit. If you export rarity data, export the method alongside the score.

> `trait-gpt describe 7 --json`


## 2026-12-01 — AI/rarity tip: Reservoir tokenIds arrive as strings — sometimes 'contract:tokenId'

The Reservoir v7 API returns tokenId as an int for some contracts and `0xcontract:tokenId` strings for others. trait-gpt's parser splits on the last ':' and coerces to int, with tests pinning both forms. If you parse ERC-721 data from any API, expect the string form and normalize early — a crash halfway through a batch is the alternative.

> `python -c "from trait_gpt.collection import load_collection; c = load_collection(); print(c.n_tokens, 'tokens')"`


## 2026-12-02 — AI/rarity tip: The rarity curve tells you more than the #1 token

A collection with one ultra-rare token and 23 near-identical commons has a different market dynamic than one with a smooth rarity curve. Plot the score distribution, not just the leaderboard: trait-gpt's app shows the full table plus trait-frequency bars, which makes the shape of the collection visible at a glance. Extrapolating from the top-1 alone is how bad flips happen.

> `trait-gpt stats`


## 2026-12-03 — AI/rarity tip: Procedural placeholder art keeps demos legal and offline

Hotlinking real NFT images into a demo repo is both fragile and legally iffy. trait-gpt renders each token's portrait deterministically from its traits (PIL, pure shapes, seeded jitter) — every demo, screenshot, and CI run has images without a single external URL. Artists can swap in real art by pointing the fixture at local files.

> `python -m trait_gpt.cli describe 7 --image-out /tmp/cat7.png`


## 2026-12-04 — AI/rarity tip: Cache images by content hash, not by token id

trait-gpt's remote-image cache keys files by the URL's sha256, so the same image is never downloaded twice and two tokens sharing an image share a cache entry. Keying by token id double-downloads shared art and breaks when a token's metadata changes. If you fetch metadata at all, make the cache key the content address, not the identity.

> `trait-gpt tags 7 --clip --json`


## 2026-12-05 — AI/rarity tip: Zero-shot models need your vocabulary — trait names are not visual attributes

CLIP was trained on natural language about *images*, so 'background=gold' scores poorly as a candidate but 'lustrous gold' and 'metallic' score well. Map trait values to visual adjectives before tagging, or accept tags that describe the art style instead of the metadata. trait-gpt's keyword fallback is exactly that map — and it doubles as a good CLIP candidate list.

> `trait-gpt tags 7`


## 2026-12-06 — AI/rarity tip: Streamlit caching: cache resources once, cache data by input

`@st.cache_resource` reuses the loaded model pipeline across reruns (a 600 MB CLIP load should happen once, not per click); `@st.cache_data` memoizes the rarity DataFrame keyed by its arguments. Failing to split the two makes every interaction in your gallery pay the full model-load cost. trait-gpt's app.py shows the pattern.

> `streamlit run app.py`


## 2026-12-07 — AI/rarity tip: pandas 3 changed defaults — write assertions, not assumptions

Newer pandas majors change copy semantics and value handling in quiet ways. trait-gpt's `as_dataframe` builds the rarity table from explicit dict rows (`pd.DataFrame([...])`) instead of relying on index/column inference, and the CLI JSON path never touches pandas at all. When your analysis layer and display layer disagree, the golden tests catch it.

> `python -m pytest tests/test_rarity.py -q`


## 2026-12-08 — AI/rarity tip: A rarity API should degrade the same way the demo does

trait-gpt's `load_collection` resolves: local file path → fixture; anything else → Reservoir (key required); nothing → bundled fixture. Same function, three behaviors, all documented in the docstring, all covered by tests. When your loader has fallbacks, encode the fallback *order* in code and tests — prose in a README drifts, tests don't.

> `python -c "from trait_gpt.collection import load_collection; print(load_collection().name)"`


## 2026-12-09 — AI/rarity tip: Test the demo path, not just the library

Library tests prove the math; a CLI smoke test proves the product. trait-gpt's suite runs the real entry point in-process (`main([...])`) and asserts on JSON output, unknown-token exits, and the no-argument fixture default — plus a golden check that the bundled fixture's #7 is rank 1 (score 17.0). If the demo breaks, a test fails.

> `trait-gpt rank --json`


## 2026-12-10 — AI/rarity tip: Document the formula in the README and in the code — twice is not enough

trait-gpt's rarity formula lives in `trait_gpt/rarity.py`'s module docstring (with the worked rare3 example), in `docs/` section of the README, and in the golden test's comments. Three places, one formula, zero drift — because the tests would fail if any of them contradicted the implementation. A formula you can't reproduce from the README is a bug waiting to happen.

> `head -40 trait_gpt/rarity.py`


## 2026-12-11 — AI/rarity tip: Pause-able automation beats deletable automation

The Daily Green script respects a `.daily-pause` file or `DAILY_GREEN_PAUSE=1` before doing anything, it is idempotent per day, and it backfills missed days with dated commits — so stopping it is a deliberate, reversible act, not a git surgery. Automations that can only be removed by deleting files get removed by accidents.

> `python scripts/daily_update.py`


## 2026-12-12 — AI/rarity tip: Batch framing matters more than the model choice

A description of '#7: It gazes out with striking sapphire eyes' beats a caption of 'a cat' every single time for rarity use cases — because the value is in *trait grounding*, not generic accuracy. That's why trait-gpt's default describer is the deterministic template path and BLIP is the optional upgrade. Pick your output's information goal before you pick its model.

> `trait-gpt describe 7 && trait-gpt describe 7 --blip`


## 2026-12-13 — AI/rarity tip: Statistical rarity is just N / count — understand it before scoring

The classic trait rarity of a value is `N / count(value)`: a trait value held by 1 of 24 tokens scores 24.0, one held by 12 scores 2.0. Every serious rarity engine (trait-gpt included) starts here. The subtle part is aggregation: mean over traits (trait-count-normalized, what trait-gpt scores) vs plain sum. Two tokens can tie on the mean yet differ wildly on the sum — pick one convention, document it, and never mix the two in one table.

> `trait-gpt rank --json`


## 2026-12-14 — AI/rarity tip: Rarity ≠ value. Never present them as the same thing

A token can be the statistically rarest in a collection and still worthless, because rarity only measures trait *scarcity*, not aesthetic demand or community history. trait-gpt calls its output a rarity score — not a price forecast — and the README says the NFT market has cooled. If you build on top of this, keep the distinction crisp in your UI too.

> `trait-gpt rank --top 3`


## 2026-12-15 — AI/rarity tip: Trait-count normalization stops 'more traits = rarer' bias

A token with 8 traits accumulates a bigger rarity *sum* than an otherwise identical token with 4 — pure bias, not information. Normalizing by trait count (scoring the mean trait rarity, which trait-gpt does) puts every token on the same footing, so a 4-trait token can beat an 8-trait token on merit. Golden test: tokens that tie on the mean must tie on the rank, regardless of their sums.

> `trait-gpt rank --top 5`


## 2026-12-16 — AI/rarity tip: Competition ranking ('1224') is the honest way to rank ties

Olympic-style competition ranking gives tied tokens the same rank and then skips: scores [3.0, 2.25, 2.25, 1.5] rank as 1, 2, 2, 4 — no fake ordering between equals, and the total number of rank-1 tokens is visible. Dense ranking ('1233') and ordinal ranking both misrepresent ties. trait-gpt's `rank_collection` uses competition ranking, and its golden tests pin the 1,1,3 pattern.

> `trait-gpt rank`


## 2026-12-17 — AI/rarity tip: Percentiles need a defined direction — 0.0 is rarest here

Sites differ: some report percentile 99 for the rarest, others 0. trait-gpt defines percentile = 100 * (rank-1) / (N-1) so 0.0 means rarest and 100.0 means most common, and the Streamlit app renders a progress bar as 1.0 - percentile/100 so the rarest token shows a full bar. Document your direction in one sentence; a silent convention flip breaks every downstream comparison.

> `trait-gpt rank --top 1 --json`


## 2026-12-18 — AI/rarity tip: CLIP zero-shot tagging: fixed candidate list beats free-form prompts

Zero-shot image classification scores the image against *your* candidate labels — the output can only be as good as the list. Use a curated, distinct label set ("pixel art", "royal crown", "vaporwave"…), keep labels short and visual, and drop candidates below a confidence floor (trait-gpt keeps score >= top * 0.01). Broad overlapping labels make the model hedge and the tags go mushy.

> `trait-gpt tags 7 --clip`


## 2026-12-19 — AI/rarity tip: Small models on CPU are a feature, not a compromise

CLIP ViT-B/32 zero-shot tags a 384×384 image in well under a second on a laptop CPU once the model is loaded. BLIP-base captions one in a few seconds. For batch jobs, load the pipeline once and reuse it (Streamlit `@st.cache_resource` does exactly this) — pipeline construction is the expensive part, inference is cheap.

> `pip install -r requirements.txt && streamlit run app.py`


## 2026-12-20 — AI/rarity tip: Graceful degradation: model paths must never be hard requirements

A demo that dies when a model can't download is a broken demo. trait-gpt's rule: CLIP missing → keyword tags derived from traits (labeled `keyword`); BLIP missing → template description (labeled `template`). Every result carries a `method` field so the UI can say exactly which path produced it — an honest fallback beats a silent fake.

> `trait-gpt tags 7`


## 2026-12-21 — AI/rarity tip: Golden tests pin the math; mocks pin the plumbing

Rarity formulas deserve golden tests with hand-computed expected values (trait-gpt ships rare3.json: three tokens whose scores 2.25 / 1.5 / 2.25 and ranks 1 / 3 / 1 are verified by hand in the test docstring). Model code deserves mocks — a fake pipeline returning canned scores verifies label selection and thresholding without downloading 600 MB. Keep the suite green with no network.

> `python -m pytest tests/ -q`


## 2026-12-22 — AI/rarity tip: Determinism is a feature: same input, same output, same bytes

trait-gpt's rarity engine is pure math (no randomness), its fixture regenerates byte-identically from a fixed seed, and its procedural token art renders to identical PNG bytes every run — all pinned by tests. When numbers or images shift run-to-run, users can't reproduce your claims. Any randomness you add (art jitter, tie-breaking) needs a documented, fixed seed.

> `python data/fixtures/make_fixture.py`


## 2026-12-23 — AI/rarity tip: A bundled fixture makes the demo work with zero keys and zero network

Real collection APIs need keys; model hubs need bandwidth. trait-gpt ships an offline fixture collection (24 Pixel Cats, 4 traits, procedurally rendered art) so `streamlit run app.py` shows the full rarity → tags → descriptions pipeline with no environment setup. The Reservoir client is a real optional path — the fixture is the guarantee.

> `streamlit run app.py`


## 2026-12-24 — AI/rarity tip: Template descriptions with trait interpolation are grammatically tricky — handle articles

English articles depend on the noun: 'a crown' but 'aviator goggles' and 'no accessory'. A naive 'wearing a {value}' template produces 'wearing a goggles'. trait-gpt's template path keeps a small article map for accessories and falls back to trait-specific sentence templates for everything else. If your templates interpolate nouns, ship an article table and test it (`test_accessory_articles`).

> `trait-gpt describe 7`


## 2026-12-25 — AI/rarity tip: Label which model path ran — in the data, not just the UI

trait-gpt returns `method: clip | keyword` on every tag result and `template | blip` on every description, so logs, JSON exports, and notebooks all know what produced each value. A result without provenance is a claim you can't audit. If you export rarity data, export the method alongside the score.

> `trait-gpt describe 7 --json`


## 2026-12-26 — AI/rarity tip: Reservoir tokenIds arrive as strings — sometimes 'contract:tokenId'

The Reservoir v7 API returns tokenId as an int for some contracts and `0xcontract:tokenId` strings for others. trait-gpt's parser splits on the last ':' and coerces to int, with tests pinning both forms. If you parse ERC-721 data from any API, expect the string form and normalize early — a crash halfway through a batch is the alternative.

> `python -c "from trait_gpt.collection import load_collection; c = load_collection(); print(c.n_tokens, 'tokens')"`


## 2026-12-27 — AI/rarity tip: The rarity curve tells you more than the #1 token

A collection with one ultra-rare token and 23 near-identical commons has a different market dynamic than one with a smooth rarity curve. Plot the score distribution, not just the leaderboard: trait-gpt's app shows the full table plus trait-frequency bars, which makes the shape of the collection visible at a glance. Extrapolating from the top-1 alone is how bad flips happen.

> `trait-gpt stats`


## 2026-12-28 — AI/rarity tip: Procedural placeholder art keeps demos legal and offline

Hotlinking real NFT images into a demo repo is both fragile and legally iffy. trait-gpt renders each token's portrait deterministically from its traits (PIL, pure shapes, seeded jitter) — every demo, screenshot, and CI run has images without a single external URL. Artists can swap in real art by pointing the fixture at local files.

> `python -m trait_gpt.cli describe 7 --image-out /tmp/cat7.png`


## 2026-12-29 — AI/rarity tip: Cache images by content hash, not by token id

trait-gpt's remote-image cache keys files by the URL's sha256, so the same image is never downloaded twice and two tokens sharing an image share a cache entry. Keying by token id double-downloads shared art and breaks when a token's metadata changes. If you fetch metadata at all, make the cache key the content address, not the identity.

> `trait-gpt tags 7 --clip --json`


## 2026-12-30 — AI/rarity tip: Zero-shot models need your vocabulary — trait names are not visual attributes

CLIP was trained on natural language about *images*, so 'background=gold' scores poorly as a candidate but 'lustrous gold' and 'metallic' score well. Map trait values to visual adjectives before tagging, or accept tags that describe the art style instead of the metadata. trait-gpt's keyword fallback is exactly that map — and it doubles as a good CLIP candidate list.

> `trait-gpt tags 7`


## 2026-12-31 — AI/rarity tip: Streamlit caching: cache resources once, cache data by input

`@st.cache_resource` reuses the loaded model pipeline across reruns (a 600 MB CLIP load should happen once, not per click); `@st.cache_data` memoizes the rarity DataFrame keyed by its arguments. Failing to split the two makes every interaction in your gallery pay the full model-load cost. trait-gpt's app.py shows the pattern.

> `streamlit run app.py`


## 2027-01-01 — AI/rarity tip: pandas 3 changed defaults — write assertions, not assumptions

Newer pandas majors change copy semantics and value handling in quiet ways. trait-gpt's `as_dataframe` builds the rarity table from explicit dict rows (`pd.DataFrame([...])`) instead of relying on index/column inference, and the CLI JSON path never touches pandas at all. When your analysis layer and display layer disagree, the golden tests catch it.

> `python -m pytest tests/test_rarity.py -q`


## 2027-01-02 — AI/rarity tip: A rarity API should degrade the same way the demo does

trait-gpt's `load_collection` resolves: local file path → fixture; anything else → Reservoir (key required); nothing → bundled fixture. Same function, three behaviors, all documented in the docstring, all covered by tests. When your loader has fallbacks, encode the fallback *order* in code and tests — prose in a README drifts, tests don't.

> `python -c "from trait_gpt.collection import load_collection; print(load_collection().name)"`

