import json
from datetime import datetime

import pytest
from pydantic import ValidationError

from app.matcher import MAX_TURNS, Intake, MatchError, build_user_message, run_match, run_tool
from tests.fakes import FakeClaude, final_answer, refusal, tool_use

NOW = datetime(2026, 12, 1, 17, 30)  # a Tuesday evening
INTAKE = Intake(need="Family of 4 needs food tonight", zip_code="00102", client_language="es", summary_language="es")


def answer(matches, status="matches", summary="Resumen", reason=""):
    return {"status": status, "matches": matches, "client_summary": summary, "no_match_reason": reason}


def test_happy_path_runs_tool_then_returns_csv_facts():
    fake = FakeClaude([
        tool_use({"category": "food", "zip_code": "00102"}),
        final_answer(answer([{"resource_id": "R002", "why_it_matches": "Hot dinner tonight."}])),
    ])
    result = run_match(INTAKE, client=fake, now=NOW)

    assert result["status"] == "matches"
    match = result["matches"][0]
    assert match["resource"]["id"] == "R002"
    assert match["resource"]["phone"] == "(555) 555-0102"  # from the CSV, not from Claude
    assert result["client_summary"] == "Resumen"

    # The second request must carry the real search results back to Claude.
    tool_result = fake.calls[1]["messages"][-1]["content"][0]
    assert tool_result["tool_use_id"] == "toolu_1"
    assert tool_result["is_error"] is False
    assert "R002" in tool_result["content"]


def test_guard_drops_invented_ids():
    fake = FakeClaude([
        final_answer(answer([
            {"resource_id": "R999", "why_it_matches": "Made up"},
            {"resource_id": "R001", "why_it_matches": "Real"},
            {"resource_id": "R001", "why_it_matches": "Duplicate"},
            {"resource_id": "", "why_it_matches": "Empty placeholder"},
        ])),
    ])
    result = run_match(INTAKE, client=fake, now=NOW)

    assert [m["resource"]["id"] for m in result["matches"]] == ["R001"]
    assert result["dropped_ids"] == ["R999"]


def test_all_invented_ids_becomes_no_match_and_hides_summary():
    fake = FakeClaude([final_answer(answer([{"resource_id": "FAKE-1", "why_it_matches": "x"}], summary="Go to Fake Pantry"))])
    result = run_match(INTAKE, client=fake, now=NOW)

    assert result["status"] == "no_match"
    assert result["client_summary"] == ""  # it named a resource we can't verify
    assert "could not be verified" in result["no_match_reason"]


def test_no_match_passes_through():
    fake = FakeClaude([final_answer(answer([], status="no_match", reason="Nothing serves that ZIP."))])
    result = run_match(INTAKE, client=fake, now=NOW)
    assert result["status"] == "no_match"
    assert result["no_match_reason"] == "Nothing serves that ZIP."


def test_unreadable_json_is_a_friendly_error():
    with pytest.raises(MatchError):
        run_match(INTAKE, client=FakeClaude([final_answer("not json")]), now=NOW)


def test_refusal_is_a_friendly_error():
    with pytest.raises(MatchError):
        run_match(INTAKE, client=FakeClaude([refusal()]), now=NOW)


def test_tool_loop_is_capped():
    fake = FakeClaude([tool_use({"category": "food"}) for _ in range(MAX_TURNS)])
    with pytest.raises(MatchError, match="too many steps"):
        run_match(INTAKE, client=fake, now=NOW)
    assert len(fake.calls) == MAX_TURNS


def test_bad_tool_input_goes_back_to_claude_as_an_error():
    text, is_error = run_tool("search_resources", {"category": "pizza"})
    assert is_error and "Unknown category" in text
    text, is_error = run_tool("search_resources", {"surprise": 1})
    assert is_error
    text, is_error = run_tool("delete_everything", {})
    assert is_error


def test_tool_result_is_csv_json():
    text, is_error = run_tool("search_resources", {"category": "food", "zip_code": "00106", "language": "en"})
    assert not is_error
    assert "R038" in {r["id"] for r in json.loads(text)}


def test_user_message_wraps_intake_and_sets_language():
    message = build_user_message(INTAKE, NOW)
    assert "Tuesday 2026-12-01 17:30" in message
    assert "<intake>" in message and "Need: Family of 4 needs food tonight" in message
    assert message.endswith("Write client_summary in Spanish.")


def test_intake_validation():
    with pytest.raises(ValidationError):
        Intake(need="food", zip_code="abc")
    with pytest.raises(ValidationError):
        Intake(need="")
    with pytest.raises(ValidationError):
        Intake(need="food", summary_language="fr")
