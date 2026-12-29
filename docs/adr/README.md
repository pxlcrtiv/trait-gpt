# Architecture Decision Records

Single-context layout: all ADRs for this repo live here, alongside the root `CONTEXT.md`.

## Naming

`YYYY-MM-DD-short-title.md` — e.g. `2026-01-15-event-sourced-orders.md`.

## When to write one

Record a decision when it is expensive to reverse or explains a significant choice
(framework, data store, layout, public interface). The `/domain-modeling` skill
(through `/grill-with-docs` and `/improve-codebase-architecture`) creates these
lazily — don't write ADRs speculatively.

## Reading

The engineering skills read `CONTEXT.md` and any ADR touching the area before
proposing changes; see `docs/agents/domain.md`.
