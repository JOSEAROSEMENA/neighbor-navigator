import pytest

from app.resources import RESOURCES, is_open_at, search_resources


def ids(results):
    return {r["id"] for r in results}


def test_loads_all_rows_and_splits_lists():
    assert len(RESOURCES) == 40
    assert RESOURCES["R001"]["languages"] == ["en", "es"]
    assert RESOURCES["R001"]["service_zips"] == ["00102", "00105"]


def test_filters_by_category_and_zip():
    found = ids(search_resources(category="food", zip_code="00106"))
    assert "R038" in found  # Lakeview-only pantry
    assert "R001" not in found  # Eastside pantry doesn't serve 00106


def test_filters_by_language():
    found = ids(search_resources(language="vi"))
    assert "R008" in found
    assert all("vi" in RESOURCES[i]["languages"] for i in found)


def test_walk_in_only_excludes_referral_programs():
    assert "R014" not in ids(search_resources(category="housing", walk_in_only=True))


def test_open_at_regular_hours():
    pantry = RESOURCES["R001"]  # Mon;Wed;Fri 16:00-19:00
    assert is_open_at(pantry, "Mon", "17:00")
    assert not is_open_at(pantry, "Tue", "17:00")  # closed that day
    assert not is_open_at(pantry, "Mon", "19:00")  # closing time is exclusive


def test_open_at_overnight_and_24h():
    shelter = RESOURCES["R013"]  # 18:00-08:00
    assert is_open_at(shelter, "Tue", "02:00")
    assert not is_open_at(shelter, "Tue", "12:00")
    assert is_open_at(RESOURCES["R011"], "Sun", "03:00")  # 24h fridge


def test_open_now_filter():
    found = ids(search_resources(category="food", open_day="Tue", open_at="18:00"))
    assert "R002" in found  # daily hot meal 17:00-19:00
    assert "R001" not in found  # closed Tuesdays


def test_bad_arguments_raise_readable_errors():
    with pytest.raises(ValueError, match="Unknown category"):
        search_resources(category="pizza")
    with pytest.raises(ValueError, match="needs open_day"):
        search_resources(open_at="18:00")
    with pytest.raises(ValueError, match="HH:MM"):
        search_resources(open_day="Mon", open_at="6pm")
