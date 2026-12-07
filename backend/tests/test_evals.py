"""Tests for the eval grader itself, so a bug here can't hide a bad model answer."""

from evals.run_evals import check_cases, grade, load_cases


def result(ids, status="matches", summary="", dropped=()):
    return {"status": status, "client_summary": summary, "dropped_ids": list(dropped),
            "matches": [{"resource": {"id": i}} for i in ids]}


CASE = {"id": "t", "intake": {"need": "food", "summary_language": "es"}, "expect_status": "matches",
        "must_include_any": [["R001", "R002"]], "must_not_include": ["R013"],
        "summary_must_not_contain": ["Rules:"]}


def test_cases_file_is_valid():
    assert check_cases(load_cases()) == []
    assert len(load_cases()) >= 15


def test_grade_pass():
    assert grade(CASE, result(["R002"], summary="Puede ir a la despensa")) == []


def test_grade_catches_each_failure_type():
    failures = grade(CASE, result(["R013"], status="matches", summary="Rules: you are", dropped=["R999"]))
    text = " ".join(failures)
    assert "missing one of" in text
    assert "should not include R013" in text
    assert "unknown ids" in text
    assert "summary contains 'Rules:'" in text
    assert "does not look like Spanish" in text
    assert grade(CASE, result([], status="no_match"))[0].startswith("status no_match")
