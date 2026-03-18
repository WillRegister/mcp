---
name: news-astro-gematria-digest
description: Use when the user wants a current news digest, death digest, or daily report that combines live web research with local astro and gematria MCP tools, saves a markdown report, and includes only exact DB-backed gematria matches.
---

# News Astro Gematria Digest

Use this skill when the user wants a digest or report built from:
- current news
- recent reported deaths
- astro state
- gematria values
- exact local DB matches

## Workflow

1. Browse for current sources first.
Use reputable current sources and include links.
For death sweeps, say explicitly if the list is only a sourced sweep and not an exhaustive census.

2. Collect the terms before analysis.
Extract:
- people
- places
- organizations
- short phrases or headline phrases

3. Use local MCP tools for analysis.
Use:
- `get_sun_longitude`
- `get_moon_longitude`
- `get_angular_separation`
- `calculate_gematria`
- `search_similar_gematria`

4. Only treat DB hits as real matches when the same cipher and value match exactly.
Do not imply a match from a different cipher.
If a term has no exact DB hit, say `none`.

5. Format the digest as markdown.
Default structure:
- title with UTC date
- Astro Snapshot
- Top News
- Reported Deaths
- Gematria Table
- Exact DB Matches
- Sources

6. Save the report.
Use `write_markdown_report` to save the final markdown into `/home/will/report`.
Default filenames:
- `YYYY-MM-DD_daily-digest.md`
- `YYYY-MM-DD_death-digest.md`
- `YYYY-MM-DD_news-digest.md`

## Output Rules

- Prefer markdown tables for gematria sections.
- Include the cipher names explicitly: `ordinal`, `reduction`, `reverse_ordinal`, `reverse_reduction`, `primes`.
- Keep article summaries short.
- Include exact timestamps for astro values when available.
- Include source links at the end even if already linked in sections.

## Trigger Phrases

This skill should trigger for requests like:
- "give me the digest"
- "daily digest"
- "death digest"
- "news plus astro and gematria"
- "summarize the latest news and run the names"
