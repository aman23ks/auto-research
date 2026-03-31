from __future__ import annotations

from .messages import RetrieverOutput, Snippet


MOCK_SNIPPETS = {
    "transformer": [
        Snippet(
            title="Attention Is All You Need",
            url="https://arxiv.org/abs/1706.03762",
            text=(
                "The Transformer replaces recurrence with self-attention, allowing each token to "
                "attend to all others in parallel. The model uses multi-head attention, positional "
                "encodings, residual connections, and feed-forward sublayers."
            ),
        ),
        Snippet(
            title="Transformer (machine learning model)",
            url="https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)",
            text=(
                "Transformers became foundational for modern language models because they scale well "
                "with data and compute and handle long-range dependencies more effectively than many "
                "earlier recurrent architectures."
            ),
        ),
    ],
    "hallucinate": [
        Snippet(
            title="Hallucination in natural language generation",
            url="https://en.wikipedia.org/wiki/Hallucination_(artificial_intelligence)",
            text=(
                "Hallucination refers to model outputs that are fluent but unsupported, fabricated, "
                "or inconsistent with source material or world knowledge."
            ),
        ),
        Snippet(
            title="Survey on LLM Hallucination",
            url="https://arxiv.org/abs/2311.05232",
            text=(
                "Proposed causes include exposure bias, poor grounding, decoding issues, data quality "
                "limitations, and overconfident generation. Mitigations include retrieval grounding, "
                "verification, better fine-tuning, and uncertainty-aware prompting."
            ),
        ),
    ],
    "lithium": [
        Snippet(
            title="Lithium mining overview",
            url="https://en.wikipedia.org/wiki/Lithium",
            text=(
                "Lithium extraction can consume significant water in arid regions, potentially affecting "
                "local ecosystems and communities, especially where brine extraction is common."
            ),
        ),
        Snippet(
            title="EV battery supply chain impacts",
            url="https://www.iea.org/reports/global-supply-chains-of-ev-batteries",
            text=(
                "Battery supply chains create both economic opportunities and environmental and social risks, "
                "including land use impacts, labor concerns, and pressure on local governance."
            ),
        ),
    ],
}


def choose_mock_payload(question: str) -> RetrieverOutput:
    lower = question.lower()
    if "transformer" in lower:
        key = "transformer"
    elif "hallucinat" in lower:
        key = "hallucinate"
    elif "lithium" in lower:
        key = "lithium"
    else:
        key = "transformer"
    return RetrieverOutput(snippets=MOCK_SNIPPETS[key])
