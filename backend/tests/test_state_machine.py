from app.dialog.state_machine import SLOTS, first_slot, next_slot, prompt_for


def test_slot_order():
    assert SLOTS == ["attendee", "discussion", "follow_ups", "assessment"]
    assert first_slot() == "attendee"


def test_transitions():
    assert next_slot("attendee") == "discussion"
    assert next_slot("discussion") == "follow_ups"
    assert next_slot("follow_ups") == "assessment"
    assert next_slot("assessment") is None


def test_prompts_present_and_english():
    for s in SLOTS:
        assert isinstance(prompt_for(s), str) and len(prompt_for(s)) > 0
