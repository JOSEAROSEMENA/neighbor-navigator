"""A fake Claude client for tests: no network, no API key, no cost.

It returns pre-scripted responses in order and records every request, so a
test can check exactly what our code sent to Claude.
"""

import json
from types import SimpleNamespace


def tool_use(tool_input, block_id="toolu_1", name="search_resources"):
    """A response where Claude asks to call a tool."""
    block = SimpleNamespace(type="tool_use", id=block_id, name=name, input=tool_input)
    return SimpleNamespace(stop_reason="tool_use", content=[block])


def final_answer(answer):
    """A response where Claude gives its final JSON answer."""
    text = answer if isinstance(answer, str) else json.dumps(answer)
    return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text=text)])


def refusal():
    return SimpleNamespace(stop_reason="refusal", content=[])


class FakeClaude:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []  # kwargs of every messages.create call
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        # Snapshot the history: run_match keeps appending to the same list.
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        if not self._responses:
            raise AssertionError("FakeClaude ran out of scripted responses")
        return self._responses.pop(0)
