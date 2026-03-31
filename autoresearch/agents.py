from __future__ import annotations

from dataclasses import dataclass

from .config import Settings
from .llm import LLMClient
from .messages import (
    CriticInput,
    CriticOutput,
    PlannerInput,
    PlannerOutput,
    RetrieverInput,
    RetrieverOutput,
    SummarizerInput,
    SummarizerOutput,
    WriterInput,
)
from .mock_data import choose_mock_payload
from .retrieval import WebRetriever


JSON_ONLY = "Return ONLY valid JSON. Do not wrap it in markdown fences."


@dataclass
class PlannerAgent:
    settings: Settings
    llm: LLMClient
    mock: bool = False

    def run(self, payload: PlannerInput) -> PlannerOutput:
        if self.mock:
            return PlannerOutput(
                sub_questions=[
                    "What is the core problem or topic being studied?",
                    "What mechanisms or components explain how it works?",
                    "What are the main innovations, impacts, or proposed mitigations?",
                ],
                keywords=[
                    payload.question.split()[:5],
                    payload.question.split()[:5] + ["mechanism"],
                    payload.question.split()[:5] + ["applications", "limitations"],
                ],
                scope=f"Focused overview of: {payload.question}",
            )

        return self.llm.complete_json(
            system_prompt=(
                "You are a research planner. Decompose the question into 3 to 6 focused sub-questions, "
                "aligned keyword lists, and a concise scope. " + JSON_ONLY
            ),
            user_prompt=(
                "Input question:\n"
                f"{payload.question}\n\n"
                "Required schema:\n"
                '{"sub_questions":["..."],"keywords":[["..."]],"scope":"..."}\n'
                "WARNING: The keywords array must align exactly 1:1 with the sub_questions array."
            ),
            schema=PlannerOutput,
        )


@dataclass
class RetrieverAgent:
    settings: Settings
    mock: bool = False

    def __post_init__(self) -> None:
        self.web = WebRetriever(self.settings)

    def run(self, payload: RetrieverInput) -> RetrieverOutput:
        if self.mock:
            return choose_mock_payload(payload.sub_question)
        return self.web.retrieve(payload.keywords)


@dataclass
class SummarizerAgent:
    settings: Settings
    llm: LLMClient
    mock: bool = False

    def run(self, payload: SummarizerInput) -> SummarizerOutput:
        if self.mock:
            facts = []
            for snippet in payload.snippets[:4]:
                facts.append(
                    {
                        "claim": snippet.text,
                        "source_url": snippet.url,
                        "confidence": 0.8,
                        "sub_question": payload.sub_question,
                        "possibly_unreliable": "wikipedia" not in snippet.url.lower() and "arxiv" not in snippet.url.lower(),
                    }
                )
            return SummarizerOutput.model_validate({"facts": facts})

        snippet_block = [
            {"title": s.title, "url": s.url, "text": s.text}
            for s in payload.snippets
        ]
        return self.llm.complete_json(
            system_prompt=(
                "You summarize research snippets into 3 to 5 factual claims for one sub-question. "
                "Include source_url, confidence from 0 to 1, sub_question, and possibly_unreliable. "
                "Only use the provided snippets. " + JSON_ONLY
            ),
            user_prompt=(
                f"Sub-question: {payload.sub_question}\n"
                f"Snippets: {snippet_block}\n\n"
                'Required schema: {"facts":[{"claim":"...","source_url":"...","confidence":0.0,'
                '"sub_question":"...","possibly_unreliable":false}]}'
            ),
            schema=SummarizerOutput,
        )


@dataclass
class CriticAgent:
    settings: Settings
    llm: LLMClient
    mock: bool = False

    def run(self, payload: CriticInput) -> CriticOutput:
        if self.mock:
            covered = {fact.sub_question for fact in payload.all_facts}
            gaps = [sq for sq in payload.sub_questions if sq not in covered]
            return CriticOutput(
                gaps=gaps,
                requery_needed=bool(gaps),
                requery_questions=gaps,
            )

        facts_block = [fact.model_dump() for fact in payload.all_facts]
        return self.llm.complete_json(
            system_prompt=(
                "You are a critic reviewing research facts. Identify gaps, contradictions, or unanswered "
                "sub-questions. Request requery only when necessary. " + JSON_ONLY
            ),
            user_prompt=(
                f"Sub-questions: {payload.sub_questions}\n"
                f"Facts: {facts_block}\n\n"
                'Required schema: {"gaps":["..."],"requery_needed":true,"requery_questions":["..."]}'
            ),
            schema=CriticOutput,
        )


@dataclass
class WriterAgent:
    settings: Settings
    llm: LLMClient
    mock: bool = False
    writer_model: str | None = None

    def run(self, payload: WriterInput) -> str:
        if self.mock:
            sections = []
            for sub_question in payload.sub_questions:
                related = [fact for fact in payload.all_facts if fact.sub_question == sub_question]
                bullet_lines = []
                for fact in related:
                    bullet_lines.append(f"- {fact.claim} ([source]({fact.source_url}))")
                if not bullet_lines:
                    bullet_lines.append("- No reliable facts collected for this sub-question.")
                sections.append(f"## {sub_question}\n\n" + "\n".join(bullet_lines))

            return (
                f"# Research Report\n\n"
                f"## Executive Summary\n\n"
                f"This report addresses: **{payload.question}**. The findings below are limited to "
                f"facts collected by the pipeline.\n\n"
                f"## Scope\n\n{payload.scope}\n\n"
                + "\n\n".join(sections)
                + "\n\n## Limitations\n\n"
                "This draft was generated from the collected snippets only. Coverage may be incomplete, "
                "and source quality varies."
            )

        facts_block = [fact.model_dump() for fact in payload.all_facts]
        active_model = self.writer_model or self.settings.openai_writer_model
        response = self.llm.client.chat.completions.create(
            model=active_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a research report writer. Write clean Markdown with an executive summary, "
                        "one section per sub-question, inline citations using the supplied URLs, and a "
                        "limitations section. Do not introduce facts not present in the input."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Question: {payload.question}\n"
                        f"Scope: {payload.scope}\n"
                        f"Sub-questions: {payload.sub_questions}\n"
                        f"Facts: {facts_block}"
                    ),
                },
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""
