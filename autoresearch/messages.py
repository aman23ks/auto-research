from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field, HttpUrl


class PlannerInput(BaseModel):
    question: str


class PlannerOutput(BaseModel):
    sub_questions: List[str] = Field(min_length=3, max_length=6)
    keywords: List[List[str]]
    scope: str

    def model_post_init(self, __context) -> None:
        if len(self.sub_questions) != len(self.keywords):
            raise ValueError("keywords must align 1:1 with sub_questions")


class Snippet(BaseModel):
    text: str = Field(min_length=1)
    url: str
    title: str = Field(min_length=1)


class RetrieverInput(BaseModel):
    sub_question: str
    keywords: List[str]


class RetrieverOutput(BaseModel):
    snippets: List[Snippet]


class Fact(BaseModel):
    claim: str = Field(min_length=1)
    source_url: str
    confidence: float = Field(ge=0.0, le=1.0)
    sub_question: str = Field(min_length=1)
    possibly_unreliable: bool = False


class SummarizerInput(BaseModel):
    sub_question: str
    snippets: List[Snippet]


class SummarizerOutput(BaseModel):
    facts: List[Fact]


class CriticInput(BaseModel):
    all_facts: List[Fact]
    sub_questions: List[str]


class CriticOutput(BaseModel):
    gaps: List[str]
    requery_needed: bool
    requery_questions: List[str]


class WriterInput(BaseModel):
    question: str
    scope: str
    sub_questions: List[str]
    all_facts: List[Fact]


class TraceEvent(BaseModel):
    step: str
    agent: str
    input_payload: dict
    output_payload: dict
