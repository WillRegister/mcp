---
description: Fetch news, extract keywords, and run gematria analysis using the custom MCP server.
---

# Gematria News Analysis Workflow

This workflow automates the process of finding news topics and analyzing them via Gematria.

1. **Search for News**:
   - Use the built-in `search_web` tool to find recent articles on a specific topic (e.g., "AI development" or "Global Economy").

2. **Extract Key Phrases**:
   - Review the search results and identify 3-5 key phrases, headlines, or entities.

3. **Calculate Gematria**:
   - For each phrase, use the `calculate_gematria` tool from the `GematriaServer`.
   
4. **Find Matches**:
   - For each calculated value (Ordinal, Reduction, Primes), use `search_similar_gematria` to see if there are any significant matches in the database.

5. **Summarize Results**:
   - Present the findings to the user, highlighting any coincidences or patterns found in the analysis.
