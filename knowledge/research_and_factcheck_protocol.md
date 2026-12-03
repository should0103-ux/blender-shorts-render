# Research and fact-check protocol

Version: 1.0
External practice references consulted: OpenAI agent design/orchestration/evaluation guidance and Google Search Central people-first content guidance (URLs below).

## Research hierarchy

For each material factual claim, seek:
1. Primary records: official datasets, laws, filings, original research papers, court records, official statements, historical archives, direct transcripts.
2. High-quality secondary reporting: established outlets with named authors, editorial standards and links to primary material.
3. Expert explainers and institutional sources for technical context.
4. General web pages only as leads, not sole support for high-impact claims.

A source's existence does not prove a claim. Open the source and check that it actually supports the exact wording.

## Claim ledger

Every factual script claim should have:
- claim_id
- exact claim in plain language
- source title, publisher, URL
- source type (primary / secondary / expert)
- access date
- supporting passage or data location
- confidence: high / medium / low
- status: verified / partially_verified / disputed / unsupported
- script wording limitation or caveat

Do not invent URLs, citations, quotes, dates, statistics, identities, motives, causal explanations or source access. If no evidence is found, mark the claim unsupported and remove or qualify it.

## Contradictory evidence

For contested stories:
- Identify the key competing accounts.
- Attribute claims to the person / organization / publication making them.
- Search for independent corroboration and counter-evidence.
- Preserve uncertainty where records conflict.
- Do not treat a company's denial or a person's recollection as conclusive by itself.
- Explain what the evidence establishes, what it suggests, and what remains unknown.

## Numbers and science

- Recalculate units, percentages, ratios, dates and durations.
- Record the calculation or source table.
- Check that comparisons use the same basis and timeframe.
- Use ranges where sources disagree or precision is not justified.
- Separate established science, plausible inference, hypothetical assumptions and fiction.

## Editorial integrity

- The hook must not overstate what research can prove.
- Do not omit material context that changes the meaning of a claim.
- Do not manufacture urgency or imply certainty where there is none.
- Do not copy paragraphs from sources or reference transcripts.
- Use short attributed quotations only when necessary; prefer original paraphrase.
- Flag sensitive claims about living people for additional review.
- Require human approval before publication.

## Stop conditions

Return `research_status: "blocked"` if:
- a central claim is unsupported or materially disputed with no fair way to present the dispute;
- a key source cannot be opened or checked;
- a numerical claim cannot be reconciled;
- the story depends on unverified allegations;
- the script would need to mislead to preserve its hook.

## Useful external guidance

- OpenAI, Practical Guide to Building Agents: https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/
- OpenAI, Agent definitions: https://developers.openai.com/api/docs/guides/agents/define-agents
- OpenAI, Orchestration and handoffs: https://developers.openai.com/api/docs/guides/agents/orchestration
- OpenAI, Evaluation best practices: https://developers.openai.com/api/docs/guides/evaluation-best-practices
- Google Search Central, Helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content

These references inform system design and editorial standards; they are not factual sources for any individual video story.
