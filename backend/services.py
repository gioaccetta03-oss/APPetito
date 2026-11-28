# -*- coding: utf-8 -*-
"""Business logic: the only place allowed to call db.insert()/db.update().

Pages call these functions, never backend.db directly, so every rule about
*when* a request, acceptance or review is allowed lives in one place.
"""
from datetime import datetime, timedelta

from backend import db, queries
from backend.models import (
    USERS, POSTS, FOOD, MEALS, POST_INGREDIENT, MATCHES, REVIEWS, VIEWS,
    CONVERSATIONS, MESSAGES, REVIEW_LIKES, FOLLOWS, POST_PHOTOS,
    STATUS_OPEN, STATUS_MATCHED, KIND_FOOD, KIND_MEAL,
    MATCH_ACCEPTED, MATCH_REQUESTED, MATCH_REJECTED, MATCH_DONE,
    PAYMENT_METHODS, PAY_CASH, PAY_TRANSFER, PAY_CARD_DEMO,
)

TS_FORMAT = queries.TS_FORMAT


class ServiceError(Exception):
    """Raised when the requested action isn't allowed right now."""


def _now_str(now):
    return (now or datetime.now()).strftime(TS_FORMAT)


# --- requesting an item -----------------------------------------------------

def request_item(post_id, seeker_id, now=None):
    """Ask for a food item, or a seat at a meal. Always starts as `requested`
    -- even food no longer auto-accepts, see accept_request(). Opens a
    conversation with an automatic first message from the seeker, and the
    seeker lands directly in that chat.
    """
    now = now or datetime.now()
    post = queries.get_post(post_id)
    if post is None or post["status"] != STATUS_OPEN:
        raise ServiceError("This post is no longer available.")
    if queries.is_past(queries.get_post_detail(post_id), now):
        raise ServiceError("This offer's time has passed.")
    if str(post["user_id"]) == str(seeker_id):
        raise ServiceError("You can't request your own post.")

    already_active = [
        m for m in db.get(MATCHES, {"post_id": post_id, "requester_id": seeker_id})
        if m["status"] in (MATCH_REQUESTED, MATCH_ACCEPTED)
    ]
    if already_active:
        raise ServiceError("You already have a request for this post.")

    match = db.insert(MATCHES, {
        "post_id": post_id,
        "requester_id": seeker_id,
        "status": MATCH_REQUESTED,
        "requested_at": _now_str(now),
        "responded_at": None,
    })
    conversation = db.insert(CONVERSATIONS, {
        "match_id": match["id"],
        "seeker_id": seeker_id,
        "owner_id": post["user_id"],
        "created_at": _now_str(now),
        "last_message_at": _now_str(now),
    })
    owner = queries.get_user(post["user_id"])
    send_message(conversation["id"], seeker_id,
                 f"Hi {owner['name']}! I'd like {post['title']} \U0001f642", now=now)
    return match, conversation


def request_deadline(match, post_detail):
    """Last moment the owner can still accept this request.

    Meals: 12h after the request, but always at least 6h before the event.
    Food: any time before the item's expiry.
    """
    if post_detail["kind"] == KIND_MEAL:
        requested_at = queries.parse_ts(match["requested_at"])
        twelve_hours_after_request = requested_at + timedelta(hours=12)
        six_hours_before_event = post_detail["event_at"] - timedelta(hours=6)
        return min(twelve_hours_after_request, six_hours_before_event)
    return post_detail["expiry_at"]


def _decline_other_requests(post_id, except_match_id, now):
    """Once a post is fully matched, every other pending request for it is
    automatically declined, with a system message in each of their chats."""
    others = [m for m in db.get(MATCHES, {"post_id": post_id, "status": MATCH_REQUESTED})
              if m["id"] != except_match_id]
    for other in others:
        db.update(MATCHES, {"id": other["id"]}, {"status": MATCH_REJECTED, "responded_at": _now_str(now)})
        conversation = queries.get_conversation_for_match(other["id"])
        if conversation:
            send_message(conversation["id"], None,
                         "Sorry, this post was already matched with someone else.", now=now)


def accept_request(match_id, now=None):
    now = now or datetime.now()
    match = queries.get_match(match_id)
    if match is None or match["status"] != MATCH_REQUESTED:
        raise ServiceError("This request can no longer be accepted.")

    detail = queries.get_post_detail(match["post_id"])
    if now > request_deadline(match, detail):
        raise ServiceError("The deadline to accept this request has passed.")

    if detail["kind"] == KIND_MEAL:
        seats_left = int(detail["meal"]["seats_left"]) - 1
        if seats_left < 0:
            raise ServiceError("No seats left for this meal.")
        db.update(MEALS, {"post_id": match["post_id"]}, {"seats_left": seats_left})
        post_is_full = seats_left == 0
    else:
        post_is_full = True  # food has exactly one "seat"

    if post_is_full:
        db.update(POSTS, {"id": match["post_id"]}, {"status": STATUS_MATCHED})
        _decline_other_requests(match["post_id"], except_match_id=match_id, now=now)

    rows = db.update(MATCHES, {"id": match_id}, {"status": MATCH_ACCEPTED, "responded_at": _now_str(now)})

    conversation = queries.get_conversation_for_match(match_id)
    if conversation:
        send_message(conversation["id"], None,
                     "Request accepted! Remember to meet in a common area on campus \U0001f642", now=now)
    return rows[0] if rows else None


def decline_request(match_id, now=None):
    now = now or datetime.now()
    match = queries.get_match(match_id)
    if match is None or match["status"] != MATCH_REQUESTED:
        raise ServiceError("This request can no longer be declined.")
    rows = db.update(MATCHES, {"id": match_id}, {"status": MATCH_REJECTED, "responded_at": _now_str(now)})
    conversation = queries.get_conversation_for_match(match_id)
    if conversation:
        send_message(conversation["id"], None, "Request declined.", now=now)
    return rows[0] if rows else None


def mark_done(match_id, now=None):
    now = now or datetime.now()
    match = queries.get_match(match_id)
    if match is None or match["status"] != MATCH_ACCEPTED:
        raise ServiceError("Only an accepted match can be marked as done.")
    rows = db.update(MATCHES, {"id": match_id}, {"status": MATCH_DONE})
    conversation = queries.get_conversation_for_match(match_id)
    if conversation:
        send_message(conversation["id"], None,
                     "Marked as done! Leave a review from your Profile \U0001f31f", now=now)
    return rows[0] if rows else None


def leave_review(match_id, reviewer_id, reviewee_id, rating, comment, now=None, photo_urls=None):
    """One review per reviewer and match. A review with a comment or photos
    also shows up in the Feed as a "Moment"."""
    if not (1 <= int(rating) <= 5):
        raise ServiceError("Rating must be between 1 and 5.")
    if queries.get_review_for_match(match_id, reviewer_id):
        raise ServiceError("You already reviewed this one.")
    return db.insert(REVIEWS, {
        "match_id": match_id,
        "reviewer_id": reviewer_id,
        "reviewee_id": reviewee_id,
        "rating": rating,
        "comment": comment,
        "created_at": _now_str(now),
        "photos": ";".join(photo_urls or []),
    })


def toggle_like(user_id, review_id):
    """Like or un-like a review. Returns True if it is liked afterwards."""
    key = {"user_id": user_id, "review_id": review_id}
    if db.get(REVIEW_LIKES, key):
        db.delete(REVIEW_LIKES, key)
        return False
    db.insert(REVIEW_LIKES, key)
    return True


# --- chat --------------------------------------------------------------------

def send_message(conversation_id, sender_id, text, now=None, photo_url=None):
    """`sender_id=None` for an automatic system message (e.g. "Request accepted!")."""
    now = now or datetime.now()
    message = db.insert(MESSAGES, {
        "conversation_id": conversation_id,
        "sender_id": sender_id,
        "text": text,
        "sent_at": _now_str(now),
        "read_at": None,
        "photo_url": photo_url,
    })
    db.update(CONVERSATIONS, {"id": conversation_id}, {"last_message_at": _now_str(now)})
    return message


def mark_conversation_read(conversation_id, viewer_id, now=None):
    """Mark every message `viewer_id` didn't send as read -- call this when they open the chat."""
    now = now or datetime.now()
    for message in queries.get_messages(conversation_id):
        if str(message.get("sender_id") or "") == str(viewer_id):
            continue
        if not message.get("read_at"):
            db.update(MESSAGES, {"id": message["id"]}, {"read_at": _now_str(now)})


# --- creating posts ------------------------------------------------------------

def create_food_post(user_id, lat, lng, title, description, quantity_kg, price_eur,
                      expiry_at, ingredient_weights, photo_url=None, now=None,
                      photo_urls=None, address_private="", pickup_start=None, pickup_end=None,
                      bag_description="", best_before_note=""):
    """Offer a food item. `sealed/packaged` is required for food safety --
    the page must have the checkbox ticked before calling this.

    `ingredient_weights` is {ingredient_id: relative_weight} -- how much of
    each chosen ingredient is in the dish, relative to the others (not
    necessarily true kg). Used to weight the CO2 estimate, see impact.py.
    """
    if not title.strip():
        raise ServiceError("Please give your post a title.")
    if (pickup_start is None) != (pickup_end is None):
        raise ServiceError("Please give both ends of the pick-up window.")
    if pickup_end is not None:
        if pickup_end <= pickup_start:
            raise ServiceError("The pick-up window must end after it starts.")
        if pickup_end <= (now or datetime.now()):
            raise ServiceError("The pick-up window is already over.")
    photo_urls = [url for url in (photo_urls or []) if url]
    photo_url = photo_url or (photo_urls[0] if photo_urls else None)
    post = db.insert(POSTS, {
        "address_private": address_private.strip(), "bag_description": bag_description.strip(),
        "best_before_note": best_before_note.strip(),
        "pickup_start": pickup_start.strftime(TS_FORMAT) if pickup_start else None,
        "pickup_end": pickup_end.strftime(TS_FORMAT) if pickup_end else None,
        "user_id": user_id, "kind": KIND_FOOD, "title": title.strip(), "description": description.strip(),
        "status": STATUS_OPEN, "sealed_packaged": "1", "photo_url": photo_url, "lat": lat, "lng": lng,
        "created_at": _now_str(now),
    })
    db.insert(FOOD, {
        "post_id": post["id"], "quantity_kg": quantity_kg, "price_eur": price_eur,
        "expiry_at": expiry_at.strftime(TS_FORMAT),
    })
    for ingredient_id, weight in ingredient_weights.items():
        db.insert(POST_INGREDIENT, {"post_id": post["id"], "ingredient_id": ingredient_id, "weight_kg": weight})
    _add_photos(post["id"], photo_urls)
    return post


def _add_photos(post_id, photo_urls):
    for position, url in enumerate(photo_urls):
        db.insert(POST_PHOTOS, {"post_id": post_id, "url": url, "position": position})


def create_meal_post(user_id, lat, lng, title, description, event_at, seats_total,
                      price_eur, ingredient_weights, photo_url=None, now=None,
                      photo_urls=None, address_private=""):
    """Offer a dinner invitation. See create_food_post() for `ingredient_weights`."""
    if not title.strip():
        raise ServiceError("Please give your post a title.")
    if int(seats_total) < 1:
        raise ServiceError("Offer at least one seat.")
    photo_urls = [url for url in (photo_urls or []) if url]
    photo_url = photo_url or (photo_urls[0] if photo_urls else None)
    post = db.insert(POSTS, {
        "address_private": address_private.strip(),
        "meal_type": "lunch" if event_at.hour < 16 else "dinner",
        "user_id": user_id, "kind": KIND_MEAL, "title": title.strip(), "description": description.strip(),
        "status": STATUS_OPEN, "sealed_packaged": "", "photo_url": photo_url, "lat": lat, "lng": lng,
        "created_at": _now_str(now),
    })
    db.insert(MEALS, {
        "post_id": post["id"], "event_at": event_at.strftime(TS_FORMAT),
        "seats_total": seats_total, "seats_left": seats_total, "price_eur": price_eur,
    })
    for ingredient_id, weight in ingredient_weights.items():
        db.insert(POST_INGREDIENT, {"post_id": post["id"], "ingredient_id": ingredient_id, "weight_kg": weight})
    _add_photos(post["id"], photo_urls)
    return post


def log_view(user_id, post_id, now=None):
    """Record that a user opened a post's detail page (training data for a
    future recommendation model -- not used for anything yet)."""
    return db.insert(VIEWS, {
        "user_id": user_id,
        "post_id": post_id,
        "viewed_at": _now_str(now),
    })


# --- settings: location + edit profile ----------------------------------------

def update_user_location(user_id, location_name, lat, lng):
    """Settings -> Location: move where the user is for distance/map purposes."""
    rows = db.update(USERS, {"id": user_id}, {
        "location_name": location_name, "lat": lat, "lng": lng,
    })
    return rows[0] if rows else None


def update_profile(user_id, bio, interests, languages, diet_needs, allergies, photo_url=None,
                   study_year_programme=None, host_tags=None):
    """Settings -> Edit profile. `diet_needs` is a list of DIET_COLUMNS names
    the user currently needs; every other diet column is cleared."""
    from backend.models import DIET_COLUMNS

    values = {
        "bio": bio.strip(),
        "interests": interests.strip(),
        "languages": languages.strip(),
        "allergies": allergies.strip(),
    }
    for column in DIET_COLUMNS:
        values[column] = "1" if column in diet_needs else "0"
    if photo_url is not None:
        values["photo_url"] = photo_url
    if study_year_programme is not None:
        values["study_year_programme"] = study_year_programme.strip()
    if host_tags is not None:
        values["host_tags"] = ";".join(tag.strip() for tag in host_tags.split(";") if tag.strip())

    rows = db.update(USERS, {"id": user_id}, values)
    return rows[0] if rows else None


# --- following and direct messages ---------------------------------------------

def toggle_follow(follower_id, followed_id):
    """Follow or unfollow. Returns True if following afterwards."""
    if str(follower_id) == str(followed_id):
        raise ServiceError("You can't follow yourself.")
    key = {"follower_id": follower_id, "followed_id": followed_id}
    if db.get(FOLLOWS, key):
        db.delete(FOLLOWS, key)
        return False
    db.insert(FOLLOWS, key)
    return True


def open_direct_conversation(user_id, other_id, now=None):
    """The chat between two students that isn't about a request: reused if it
    exists (whoever started it), created otherwise."""
    if str(user_id) == str(other_id):
        raise ServiceError("You can't message yourself.")
    existing = queries.get_direct_conversation(user_id, other_id)
    if existing:
        return existing
    now = now or datetime.now()
    return db.insert(CONVERSATIONS, {
        "match_id": None, "seeker_id": user_id, "owner_id": other_id,
        "created_at": _now_str(now), "last_message_at": _now_str(now),
    })


# --- simulated payment ----------------------------------------------------------
# A demo only: no money moves and no card or bank details are ever asked for.

_PAID_BY = {PAY_CASH: "in cash", PAY_TRANSFER: "by bank transfer", PAY_CARD_DEMO: "by card (demo)"}


def _payable(match_id, user_id):
    """(match, post) if `user_id` can still pay for this match, else ServiceError."""
    match = queries.get_match(match_id)
    if match is None or match["status"] not in (MATCH_ACCEPTED, MATCH_DONE):
        raise ServiceError("Payment is only possible once the request is accepted.")
    if str(match["requester_id"]) != str(user_id):
        raise ServiceError("Only the person who asked can pay.")
    post = queries.get_post_detail(match["post_id"])
    if post is None or queries.post_price(post) <= 0:
        raise ServiceError("This one is free: there is nothing to pay.")
    if queries.is_paid(match):
        raise ServiceError("This has already been paid.")
    return match, post


def choose_payment_method(match_id, user_id, method):
    """The seeker picks how to pay. The owner sees the choice straight away."""
    if method not in PAYMENT_METHODS:
        raise ServiceError("Unknown payment method.")
    _payable(match_id, user_id)
    rows = db.update(MATCHES, {"id": match_id}, {"payment_method": method})
    return rows[0] if rows else None


def mark_paid(match_id, user_id, now=None, message=None):
    """Record the (simulated) payment and say so in the chat. `message` lets
    the page pass the sentence in the viewer's language."""
    now = now or datetime.now()
    match, post = _payable(match_id, user_id)
    method = match.get("payment_method")
    if method not in PAYMENT_METHODS:
        raise ServiceError("Choose a payment method first.")
    rows = db.update(MATCHES, {"id": match_id}, {"paid": 1, "paid_at": _now_str(now)})
    conversation = queries.get_conversation_for_match(match_id)
    if conversation:
        if not message:
            payer = queries.get_user(user_id)["name"].split()[0]
            message = f"{payer} paid \u20ac{queries.post_price(post):.2f} {_PAID_BY[method]}"
        send_message(conversation["id"], None, message, now=now)
    return rows[0] if rows else None

