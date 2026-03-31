# Written Analysis Template

Use this to draft your own 1–2 page reflection PDF.

## Suggested points to cover

1. Why you split the system into Planner, Retriever, Summarizer, Critic, and Writer.
2. Why JSON-only message passing helps reliability.
3. What failure modes you observed:
   - malformed JSON
   - weak retrieval
   - duplicated facts
   - source contradictions
   - shallow or incomplete summaries
4. What the critic loop improves and why it is capped at 2 iterations.
5. Cost tradeoffs:
   - cheap model for most agents
   - optional stronger model for the writer
6. Limitations of free web APIs.
7. Future improvements:
   - better retrieval
   - source ranking
   - claim verification
   - citation normalization
   - caching
