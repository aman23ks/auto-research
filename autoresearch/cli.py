from __future__ import annotations

import argparse
from pathlib import Path

from .config import Settings
from .orchestrator import Orchestrator
from .utils import slugify


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the AutoResearch multi-agent pipeline.")
    parser.add_argument("--question", required=True, help="Plain-English research question.")
    parser.add_argument("--output", default=None, help="Path to save the Markdown report.")
    parser.add_argument("--trace", default=None, help="Path to save the JSON run trace.")
    parser.add_argument("--mock", action="store_true", help="Use offline mock mode.")
    parser.add_argument("--writer-model", default=None, help="Optional model override for WriterAgent.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = Settings()

    slug = slugify(args.question)
    output = args.output or f"outputs/{slug}.md"
    trace = args.trace or f"run_traces/{slug}.json"

    orchestrator = Orchestrator(settings, mock=args.mock, writer_model=args.writer_model)
    result = orchestrator.run_and_save(question=args.question, output_path=output, trace_path=trace)

    print(f"Report saved to: {Path(output).resolve()}")
    print(f"Trace saved to:  {Path(trace).resolve()}")
    print(f"Collected facts: {len(result.facts)}")


if __name__ == "__main__":
    main()
