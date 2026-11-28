# -*- coding: utf-8 -*-
"""Relative demo dates, and the real demo data against the mockups."""
import csv
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import db, queries, scoring, seed_dates, services
from backend.models import ALL_TABLES
from frontend import photos as photo_helpers

ROOT = Path(__file__).resolve().parent.parent
APP_PY = str(ROOT / "app.py")
MORNING = datetime(2026, 11, 28, 9, 0)


@pytest.mark.parametrize("value, now, expected", [
    ("now-5m", MORNING, "2026-11-28 08:55:00"),
    ("now-2h", MORNING, "2026-11-28 07:00:00"),
    ("day-1 19:30", MORNING, "2026-11-27 19:30:00"),
    ("day+3 10:00", MORNING, "2026-12-01 10:00:00"),
    ("next(13:30) 20:00", MORNING, "2026-11-28 20:00:00"),
    ("next(13:30) 20:00", MORNING.replace(hour=13, minute=29), "2026-11-28 20:00:00"),
    ("next(13:30) 20:00", MORNING.replace(hour=13, minute=30), "2026-11-29 20:00:00"),
    ("2026-01-01 10:00:00", MORNING, "2026-01-01 10:00:00"),
    ("", MORNING, ""),
])
def test_relative_dates(value, now, expected):
    assert seed_dates.resolve(value, now) == expected


def test_only_date_columns_are_resolved():
    row = {"text": "now-5m", "sent_at": "now-5m", "pickup_end": "day+1 18:00"}
    resolved = seed_dates.resolve_row(row, MORNING)
    assert resolved["text"] == "now-5m"
    assert resolved["sent_at"] == "2026-11-28 08:55:00"
    assert resolved["pickup_end"] == "2026-11-29 18:00:00"


def test_no_csv_row_has_more_values_than_columns():
    for path in (ROOT / "data").glob("*.csv"):
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        assert all(len(row) <= len(rows[0]) for row in rows), path.name


@pytest.fixture
def real_data(monkeypatch):
    """Use the real demo data, loaded as if it were `hour` o'clock."""
    monkeypatch.setattr(db, "DATA_DIR", ROOT / "data")
    db.reset_demo_store()


def _by_title(title):
    post = [p for p in db.get("posts") if p["title"] == title][0]
    return queries.get_post_detail(post["id"])


def test_every_reference_points_at_an_existing_row(real_data):
    ids = {table: {row.get("id") for row in db.get(table)} for table in ALL_TABLES}
    for post in db.get("posts"):
        assert post["user_id"] in ids["users"]
    for match in db.get("matches"):
        assert match["post_id"] in ids["posts"] and match["requester_id"] in ids["users"]
    for review in db.get("reviews"):
        assert review["match_id"] in ids["matches"]
    for link in db.get("post_ingredient"):
        assert link["ingredient_id"] in ids["ingredients"]
    for message in db.get("messages"):
        assert message["conversation_id"] in ids["conversations"]


def test_marco_matches_the_profile_mockup(real_data):
    assert queries.get_user("10")["name"] == "Marco Bianchi"
    rating, count = queries.get_user_rating_stats("10")
    assert (round(rating, 1), count) == (4.9, 23)
    stats = queries.get_user_stats("10")
    # 18 before Task H's real Poore & Nemecek values (Mozzarella/Parmesan and
    # Dark Chocolate both moved up a lot from their old unsourced estimates)
    assert (stats["tables_hosted"], stats["guests"], round(stats["co2_kg"])) == (14, 41, 23)
    # 6 before Task 3 added the pizza-night post (3 more photos) to Marco
    assert len(queries.get_user_photos("10")) == 9
    assert _by_title("Pasta night at my place")["meal"]["seats_left"] == "2"


def test_demo_user_story(real_data):
    me = queries.get_user("1")
    assert (me["name"], me["email"]) == ("Pedro Carrá", "pedro.carra@campus.test")
    assert me["study_year_programme"] == "Erasmus student, Foreign Literature"
    pending = queries.get_pending_reviews("1")
    assert [item["post"]["title"] for item in pending] == ["Curry & chat"]
    inbox = [item["other"]["name"].split()[0] for item in queries.get_inbox("1")]
    # Tom's near the top: an accepted, still-unpaid request, to showcase the payment card.
    assert inbox[:2] == ["Marco", "Tom"] and {"Anna", "Sara"} <= set(inbox)
    moment = queries.get_moments("1")[0]
    assert moment["reviewer"]["name"].startswith("Luca") and len(moment["photos"]) == 3 and moment["liked"]
    board = {item["post"]["title"]: item for item in queries.get_offer_board("1", datetime.now())}
    assert board["Pasta night"]["post"]["meal"]["seats_left"] == "2" and len(board["Pasta night"]["pending"]) == 1
    assert (board["Fridge giveaway"]["status"], board["Fridge giveaway"]["interested"]) == ("scheduled", 1)


def test_luca_can_be_accepted_and_demo_requests_work(real_data):
    now = datetime.now()
    request = [item for item in queries.get_offer_board("1", now) if item["post"]["title"] == "Pasta night"][0]["pending"][0]
    post = queries.get_post_detail(request["post_id"])
    deadline = services.request_deadline(request, post)
    # between 13:30 - margin the meal is tomorrow, so there is normally time left
    if post["event_at"] - now > timedelta(hours=6):
        assert deadline > now
        services.accept_request(request["id"], now=now)
    potluck = _by_title("Vegetarian potluck")
    match, _conversation = services.request_item(potluck["id"], "1", now=now)
    services.accept_request(match["id"], now=now)


@pytest.mark.parametrize("page", ["welcome", "feed", "map", "messages", "profile", "offer", "post_detail",
                                  "public_profile", "conversation", "settings", "host_meal", "give_food"])
def test_every_page_runs_on_the_real_demo_data(real_data, page):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    at.session_state["selected_post_id"] = "21"
    at.session_state["viewed_user_id"] = "10"
    at.session_state["selected_conversation_id"] = "1"
    at.switch_page(f"frontend/pages/{page}.py").run()
    assert not at.exception


@pytest.mark.parametrize("title, cook, photos", [
    ("Pasta al forno night", "10", 2),
    ("Sicilian arancini night", "13", 2),
    ("Bign\u00e9 and chocolate evening", "12", 2),
    ("Five kinds of tomatoes from the market", "6", 1),
])
def test_dish_offers_have_photos_ingredients_and_show_on_the_cooks_profile(real_data, title, cook, photos):
    post = _by_title(title)
    urls = queries.get_post_photos(post)
    assert post["user_id"] == cook and len(urls) == photos and post["ingredients"]
    assert all((ROOT / url).is_file() and (ROOT / url).stat().st_size < 300_000 for url in urls)
    grid = queries.get_user_photos(cook)
    assert set(urls) <= set(grid)
    assert not grid[0].startswith("assets/placeholders/")  # real pictures first


def test_diet_flags_of_the_new_dishes(real_data):
    def allergens(title):
        return set(scoring.dish_allergens(_by_title(title)["ingredients"]))

    assert allergens("Sicilian arancini night") == {"gluten", "lactose"}
    assert {"gluten", "lactose", "eggs"} <= allergens("Bign\u00e9 and chocolate evening")
    assert allergens("Five kinds of tomatoes from the market") == set()
    assert scoring.dish_diets(_by_title("Sicilian arancini night")["ingredients"])["vegetarian"]


def test_a_missing_photo_file_falls_back_instead_of_breaking():
    missing = "assets/photos/not-there.jpg"
    assert not photo_helpers.is_real_photo(missing)
    assert photo_helpers.resolve(missing, photo_helpers.FALLBACK_POST) == photo_helpers.FALLBACK_POST
    assert photo_helpers.image_src(missing, photo_helpers.FALLBACK_POST).startswith("data:image/png")

