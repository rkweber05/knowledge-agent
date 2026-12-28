from pathlib import Path

from knowledge_agent.evaluation.dataset import EvalQuestion, ExpectedSource, load_questions

QUESTIONS_PATH = Path(__file__).parent.parent / "evals" / "questions.jsonl"
TYPES = {"paraphrase", "exact_term", "portuguese"}


def test_each_line_becomes_a_question(tmp_path):
    path = tmp_path / "questions.jsonl"
    path.write_text(
        '{"id": "q01", "type": "paraphrase", "question": "Who reviews access?", '
        '"expected_sources": [{"path": "content/handbook/security/access.md", '
        '"sections": ["Access Reviews"]}]}\n\n'
    )

    assert load_questions(path) == [
        EvalQuestion(
            id="q01",
            type="paraphrase",
            question="Who reviews access?",
            expected_sources=[
                ExpectedSource(path="content/handbook/security/access.md", sections=["Access Reviews"])
            ],
        )
    ]


def test_dataset_has_30_to_50_distinct_questions():
    questions = load_questions(QUESTIONS_PATH)

    assert 30 <= len(questions) <= 50
    assert len({question.id for question in questions}) == len(questions)
    assert len({question.question for question in questions}) == len(questions)


def test_every_question_has_a_known_type_and_an_expected_section():
    for question in load_questions(QUESTIONS_PATH):
        assert question.type in TYPES
        assert any(source.sections for source in question.expected_sources)
