from autoresearch.messages import PlannerOutput


def test_planner_output_alignment() -> None:
    payload = PlannerOutput(
        sub_questions=["a", "b", "c"],
        keywords=[["a"], ["b"], ["c"]],
        scope="test scope",
    )
    assert len(payload.sub_questions) == len(payload.keywords)
