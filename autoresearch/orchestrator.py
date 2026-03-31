from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from .agents import CriticAgent, PlannerAgent, RetrieverAgent, SummarizerAgent, WriterAgent
from .config import Settings
from .llm import LLMClient
from .messages import (
    CriticInput,
    PlannerInput,
    RetrieverInput,
    SummarizerInput,
    TraceEvent,
    WriterInput,
    Fact,
)
from .utils import write_json, write_text


@dataclass
class RunResult:
    report_markdown: str
    facts: List[Fact]
    trace: List[TraceEvent] = field(default_factory=list)


class Orchestrator:
    def __init__(self, settings: Settings, *, mock: bool = False, writer_model: str | None = None) -> None:
        llm = LLMClient(settings)
        self.settings = settings
        self.planner = PlannerAgent(settings, llm, mock=mock)
        self.retriever = RetrieverAgent(settings, mock=mock)
        self.summarizer = SummarizerAgent(settings, llm, mock=mock)
        self.critic = CriticAgent(settings, llm, mock=mock)
        self.writer = WriterAgent(settings, llm, mock=mock, writer_model=writer_model)

    def _log(self, trace: List[TraceEvent], *, step: str, agent: str, input_payload: dict, output_payload: dict) -> None:
        trace.append(
            TraceEvent(
                step=step,
                agent=agent,
                input_payload=input_payload,
                output_payload=output_payload,
            )
        )

    def run(self, question: str) -> RunResult:
        trace: List[TraceEvent] = []

        planner_input = PlannerInput(question=question)
        planner_output = self.planner.run(planner_input)
        self._log(
            trace,
            step="plan",
            agent="PlannerAgent",
            input_payload=planner_input.model_dump(),
            output_payload=planner_output.model_dump(),
        )

        all_facts: List[Fact] = []

        def collect_for_subquestion(sub_question: str, keywords: list[str], prefix: str) -> None:
            retriever_input = RetrieverInput(sub_question=sub_question, keywords=keywords)
            retriever_output = self.retriever.run(retriever_input)
            self._log(
                trace,
                step=f"{prefix}_retrieve",
                agent="RetrieverAgent",
                input_payload=retriever_input.model_dump(),
                output_payload=retriever_output.model_dump(),
            )

            summarizer_input = SummarizerInput(sub_question=sub_question, snippets=retriever_output.snippets)
            summarizer_output = self.summarizer.run(summarizer_input)
            self._log(
                trace,
                step=f"{prefix}_summarize",
                agent="SummarizerAgent",
                input_payload=summarizer_input.model_dump(),
                output_payload=summarizer_output.model_dump(),
            )
            all_facts.extend(summarizer_output.facts)

        for sub_question, keywords in zip(planner_output.sub_questions, planner_output.keywords):
            collect_for_subquestion(sub_question, keywords, "initial")

        for critic_round in range(self.settings.max_critic_iterations):
            critic_input = CriticInput(all_facts=all_facts, sub_questions=planner_output.sub_questions)
            critic_output = self.critic.run(critic_input)
            self._log(
                trace,
                step=f"critic_round_{critic_round + 1}",
                agent="CriticAgent",
                input_payload=critic_input.model_dump(),
                output_payload=critic_output.model_dump(),
            )

            if not critic_output.requery_needed:
                break

            for sub_question in critic_output.requery_questions:
                fallback_keywords = sub_question.split()[:8]
                collect_for_subquestion(sub_question, fallback_keywords, f"requery_{critic_round + 1}")

        writer_input = WriterInput(
            question=question,
            scope=planner_output.scope,
            sub_questions=planner_output.sub_questions,
            all_facts=all_facts,
        )
        report = self.writer.run(writer_input)
        self._log(
            trace,
            step="write",
            agent="WriterAgent",
            input_payload=writer_input.model_dump(),
            output_payload={"markdown_preview": report[:2000]},
        )

        return RunResult(report_markdown=report, facts=all_facts, trace=trace)

    def run_and_save(self, *, question: str, output_path: str, trace_path: str) -> RunResult:
        result = self.run(question)
        write_text(output_path, result.report_markdown)
        write_json(trace_path, [event.model_dump() for event in result.trace])
        return result
