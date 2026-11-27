# -*- coding: utf-8 -*-
"""Business logic: the only place allowed to call db.insert()/db.update().

Pages call these functions, never backend.db directly, so every rule about
*when* a reservation, acceptance or review is allowed lives in one place.
"""
from datetime import datetime, timedelta

from backend import db, queries
from backend.models import (
    POSTS, FOOD, MEALS, POST_INGREDIENT, MATCHES, REVIEWS, VIEWS,
    STATUS_OPEN, STATUS_MATCHED, KIND_FOOD, KIND_MEAL,
    MATCH_ACCEPTED, MATCH_REQUESTED, MATCH_REJECTED, MATCH_DONE,
)

TS_FORMAT = queries.TS_FORMAT


class ServiceError(Exception):
    """Raised when the requested action isn't allowed right now."""


def _now_str(now):
    return (now or datetime.now()).strftime(TS_FORMAT)


def reserve_food(post_id, user_id, now=None):
    """First come, first served: reserving food is accepted immediately."""
    post = queries.get_post(post_id)
    if post is None or post["status"] != "open":
        raise ServiceError("This item is no longer available.")
    if str(post["user_id"]) == str(user_id):
        raise ServiceError("You can't reserve your own post.")
    match = db.insert(MATCHES, {
        "post_id": post_id,
        "requester_id": user_id,
        "status": MATCH_ACCEPTED,
        "requested_at": _now_str(now),
        "responded_at": _now_str(now),
    })
    db.update(POSTS, {"id": post_id}, {"status": STATUS_MATCHED})
    return match


def request_seat(post_id, user_id, now=None):
    """Ask to join a meal. The host still has to accept, see accept_request()."""
    post = queries.get_post(post_id)
    if post is None or post["status"] != "open":
        raise ServiceError("This meal is no longer open for requests.")
    if str(post["user_id"]) == str(user_id):
        raise ServiceError("You can't request a seat at your own meal.")
    return db.insert(MATCHES, {
        "post_id": post_id,
        "requester_id": user_id,
        "status": MATCH_REQUESTED,
        "requested_at": _now_str(now),
        "responded_at": None,  # empty until the host answers
    })


def request_deadline(match, post_detail):
    """Last moment the host can still accept this meal request: 12h after the
    request, but always at least 6h before the meal itself happens."""
    requested_at = queries.parse_ts(match["requested_at"])
    twelve_hours_after_request = requested_at + timedelta(hours=12)
    six_hours_before_event = post_detail["event_at"] - timedelta(hours=6)
    return min(twelve_hours_after_request, six_hours_before_event)


def accept_request(match_id, now=None):
    now = now or datetime.now()
    match = queries.get_match(match_id)
    if match is None or match["status"] != MATCH_REQUESTED:
        raise ServiceError("This request can no longer be accepted.")

    detail = queries.get_post_detail(match["post_id"])
    if now > request_deadline(match, detail):
        raise ServiceError("The deadline to accept this request has passed.")

    seats_left = int(detail["meal"]["seats_left"]) - 1
    if seats_left < 0:
        raise ServiceError("No seats left for this meal.")
    db.update(MEALS, {"post_id": match["post_id"]}, {"seats_left": seats_left})
    if seats_left == 0:
        db.update(POSTS, {"id": match["post_id"]}, {"status": STATUS_MATCHED})

    rows = db.update(MATCHES, {"id": match_id}, {"status": MATCH_ACCEPTED, "responded_at": _now_str(now)})
    return rows[0] if rows else None


def decline_request(match_id, now=None):
    match = queries.get_match(match_id)
    if match is None or match["status"] != MATCH_REQUESTED:
        raise ServiceError("This request can no longer be declined.")
    rows = db.update(MATCHES, {"id": match_id}, {"status": MATCH_REJECTED, "responded_at": _now_str(now)})
    return rows[0] if rows else None


def mark_done(match_id):
    match = queries.get_match(match_id)
    if match is None or match["status"] != MATCH_ACCEPTED:
        raise ServiceError("Only an accepted match can be marked as done.")
    rows = db.update(MATCHES, {"id": match_id}, {"status": MATCH_DONE})
    return rows[0] if rows else None


def leave_review(match_id, reviewer_id, reviewee_id, rating, comment, now=None):
    if not (1 <= int(rating) <= 5):
        raise ServiceError("Rating must be between 1 and 5.")
    return db.insert(REVIEWS, {
        "match_id": match_id,
        "reviewer_id": reviewer_id,
        "reviewee_id": reviewee_id,
        "rating": rating,
        "comment": comment,
        "created_at": _now_str(now),
    })


def create_food_post(user_id, lat, lng, title, description, quantity_kg, price_eur,
                      expiry_at, ingredient_ids, now=None):
    """Offer a food item. `sealed/packaged` is required for food safety --
    the page must have the checkbox ticked before calling this."""
    if not title.strip():
        raise ServiceError("Please give your post a title.")
    post = db.insert(POSTS, {
        "user_id": user_id, "kind": KIND_FOOD, "title": title.strip(), "description": description.strip(),
        "status": STATUS_OPEN, "sealed_packaged": "1", "lat": lat, "lng": lng,
        "created_at": _now_str(now),
    })
    db.insert(FOOD, {
        "post_id": post["id"], "quantity_kg": quantity_kg, "price_eur": price_eur,
        "expiry_at": expiry_at.strftime(TS_FORMAT),
    })
    for ingredient_id in ingredient_ids:
        db.insert(POST_INGREDIENT, {"post_id": post["id"], "ingredient_id": ingredient_id, "weight_kg": 0})
    return post


def create_meal_post(user_id, lat, lng, title, description, event_at, seats_total,
                      price_eur, ingredient_ids, now=None):
    """Offer a dinner invitation."""
    if not title.strip():
        raise ServiceError("Please give your post a title.")
    post = db.insert(POSTS, {
        "user_id": user_id, "kind": KIND_MEAL, "title": title.strip(), "description": description.strip(),
        "status": STATUS_OPEN, "sealed_packaged": "", "lat": lat, "lng": lng,
        "created_at": _now_str(now),
    })
    db.insert(MEALS, {
        "post_id": post["id"], "event_at": event_at.strftime(TS_FORMAT),
        "seats_total": seats_total, "seats_left": seats_total, "price_eur": price_eur,
    })
    for ingredient_id in ingredient_ids:
        db.insert(POST_INGREDIENT, {"post_id": post["id"], "ingredient_id": ingredient_id, "weight_kg": 0})
    return post


def log_view(user_id, post_id, now=None):
    """Record that a user opened a post's detail page (training data for a
    future recommendation model -- not used for anything yet)."""
    return db.insert(VIEWS, {
        "user_id": user_id,
        "post_id": post_id,
        "viewed_at": _now_str(now),
    })
