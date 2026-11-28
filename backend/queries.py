# -*- coding: utf-8 -*-
"""Read-only helpers: load and join data for the pages. No writes here -- see services.py."""
from datetime import datetime

from backend import db, impact, scoring
from backend.models import (
    USERS, INGREDIENTS, POSTS, FOOD, MEALS, POST_INGREDIENT, MATCHES, REVIEWS,
    CONVERSATIONS, MESSAGES, REVIEW_LIKES, FOLLOWS, POST_PHOTOS,
    KIND_FOOD, KIND_MEAL, MATCH_ACCEPTED, MATCH_DONE, MATCH_REQUESTED,
)

TS_FORMAT = "%Y-%m-%d %H:%M:%S"


def parse_ts(value):
    """Parse a naive local timestamp string. Passing through an already-parsed
    datetime is fine too, so callers never have to check the type first."""
    if isinstance(value, datetime):
        return value
    # fromisoformat accepts both "2026-11-28 19:00:00" (CSV mode) and
    # "2026-11-28T19:00:00" (the format Supabase sends back).
    parsed = datetime.fromisoformat(str(value))
    return parsed.replace(tzinfo=None)


def get_user(user_id):
    rows = db.get(USERS, {"id": user_id})
    return rows[0] if rows else None


def get_ingredients_by_id():
    return {row["id"]: row for row in db.get(INGREDIENTS)}


def get_post(post_id):
    rows = db.get(POSTS, {"id": post_id})
    return rows[0] if rows else None


def get_post_ingredients(post_id):
    """This post's ingredients, each carrying its `weight_kg` share from
    `post_ingredient` (used to weight the CO2 average -- see impact.py)."""
    links = db.get(POST_INGREDIENT, {"post_id": post_id})
    ingredients_by_id = get_ingredients_by_id()
    result = []
    for link in links:
        ingredient = ingredients_by_id.get(link["ingredient_id"])
        if ingredient is None:
            continue
        result.append({**ingredient, "weight_kg": link.get("weight_kg")})
    return result


def get_user_rating(user_id):
    """Average rating a user has received, or None if nobody has reviewed them yet."""
    avg, _count = get_user_rating_stats(user_id)
    return avg


def get_user_rating_stats(user_id):
    """(average_rating, review_count) for a user -- the count is what lets
    scoring.bayesian_rating() shrink a brand-new user's score toward the
    community mean instead of either extreme."""
    reviews = db.get(REVIEWS, {"reviewee_id": user_id})
    if not reviews:
        return None, 0
    ratings = [float(review["rating"]) for review in reviews]
    return round(sum(ratings) / len(ratings), 2), len(ratings)


def get_community_mean_rating(default=3.5):
    """Average rating across every review on the platform -- the Bayesian
    prior that a brand-new owner's score is shrunk toward."""
    reviews = db.get(REVIEWS)
    if not reviews:
        return default
    ratings = [float(review["rating"]) for review in reviews]
    return round(sum(ratings) / len(ratings), 2)


def get_post_detail(post_id):
    """A post plus its food/meal row, owner, ingredients -- everything one screen needs."""
    post = get_post(post_id)
    if post is None:
        return None
    detail = dict(post)
    detail["ingredients"] = get_post_ingredients(post_id)
    detail["owner"] = get_user(post["user_id"])
    detail["owner_rating"], detail["owner_rating_count"] = get_user_rating_stats(post["user_id"])
    if post["kind"] == KIND_FOOD:
        food_rows = db.get(FOOD, {"post_id": post_id})
        detail["food"] = food_rows[0] if food_rows else None
        detail["expiry_at"] = parse_ts(detail["food"]["expiry_at"]) if detail["food"] else None
    else:
        meal_rows = db.get(MEALS, {"post_id": post_id})
        detail["meal"] = meal_rows[0] if meal_rows else None
        detail["event_at"] = parse_ts(detail["meal"]["event_at"]) if detail["meal"] else None
    return detail


def get_feed(kind=None, status="open", exclude_user_id=None):
    """Enriched posts, optionally filtered by kind ("food"/"meal") and status.

    `exclude_user_id` hides that user's own posts -- use it everywhere a feed
    is shown to a seeker (Feed, Map, search): a student should never be asked
    to request their own offer. Their own posts still show on their profile.
    """
    where = {"status": status} if status else {}
    posts = db.get(POSTS, where)
    if kind:
        posts = [post for post in posts if post["kind"] == kind]
    if exclude_user_id is not None:
        posts = [post for post in posts if str(post["user_id"]) != str(exclude_user_id)]
    return [get_post_detail(post["id"]) for post in posts]


def is_past(post_detail, now):
    """True once there's nothing left to ask for: the meal has started, or the
    pick-up window (or the food's expiry) is over."""
    if post_detail["kind"] == KIND_MEAL:
        ends = post_detail.get("event_at")
    else:
        ends = parse_ts(post_detail.get("pickup_end") or post_detail["expiry_at"])
    return ends is not None and ends < now


def get_user_posts(user_id):
    """All of a user's own posts, any status -- for their profile page."""
    return [get_post_detail(post["id"]) for post in db.get(POSTS, {"user_id": user_id})]


def get_user_reviews(user_id):
    return db.get(REVIEWS, {"reviewee_id": user_id})


def get_review_for_match(match_id, reviewer_id):
    """The review `reviewer_id` already left for this match, if any."""
    rows = db.get(REVIEWS, {"match_id": match_id, "reviewer_id": reviewer_id})
    return rows[0] if rows else None


def get_match(match_id):
    rows = db.get(MATCHES, {"id": match_id})
    return rows[0] if rows else None


def get_matches_for_post(post_id):
    return db.get(MATCHES, {"post_id": post_id})


def get_matches_requested_by(user_id):
    """Reservations/requests this user made as a seeker."""
    return db.get(MATCHES, {"requester_id": user_id})


def get_pending_requests_for_owner(user_id):
    """Meal requests waiting on this user, as host, to accept or decline."""
    my_post_ids = {post["id"] for post in db.get(POSTS, {"user_id": user_id})}
    return [m for m in db.get(MATCHES, {"status": MATCH_REQUESTED}) if m["post_id"] in my_post_ids]


def get_conversation(conversation_id):
    rows = db.get(CONVERSATIONS, {"id": conversation_id})
    return rows[0] if rows else None


def get_conversation_for_match(match_id):
    rows = db.get(CONVERSATIONS, {"match_id": match_id})
    return rows[0] if rows else None


def get_conversations_for_user(user_id):
    """Every conversation `user_id` is part of (as seeker or owner), most recently active first."""
    seeker_rows = db.get(CONVERSATIONS, {"seeker_id": user_id})
    owner_rows = db.get(CONVERSATIONS, {"owner_id": user_id})
    conversations = {row["id"]: row for row in seeker_rows + owner_rows}.values()
    return sorted(conversations, key=lambda row: parse_ts(row["last_message_at"]), reverse=True)


def get_messages(conversation_id):
    """A conversation's messages, oldest first."""
    messages = db.get(MESSAGES, {"conversation_id": conversation_id})
    return sorted(messages, key=lambda row: parse_ts(row["sent_at"]))


def get_unread_count(conversation_id, viewer_id):
    """Messages in this conversation not sent by `viewer_id` that they haven't read yet."""
    count = 0
    for message in get_messages(conversation_id):
        if str(message.get("sender_id") or "") == str(viewer_id):
            continue
        if not message.get("read_at"):
            count += 1
    return count


def _impact_inputs_for_match(match):
    """(weight_kg, ingredients) rescued by this match, or None if it doesn't count."""
    detail = get_post_detail(match["post_id"])
    if detail is None:
        return None
    if detail["kind"] == KIND_FOOD and detail.get("food"):
        return float(detail["food"]["quantity_kg"]), detail["ingredients"]
    return impact.KG_PER_MEAL_PORTION, detail["ingredients"]


def _completed_matches():
    """Matches that represent food actually rescued/eaten."""
    return [m for m in db.get(MATCHES) if m["status"] in (MATCH_ACCEPTED, MATCH_DONE)]


def get_community_impact():
    """Total impact across every rescued item on the platform."""
    weights, ingredient_lists = [], []
    for match in _completed_matches():
        pair = _impact_inputs_for_match(match)
        if pair:
            weights.append(pair[0])
            ingredient_lists.append(pair[1])
    return impact.total_impact(weights, ingredient_lists)


def get_user_impact(user_id):
    """Impact of the items this user personally received (as a seeker)."""
    weights, ingredient_lists = [], []
    for match in _completed_matches():
        if match["requester_id"] != user_id:
            continue
        pair = _impact_inputs_for_match(match)
        if pair:
            weights.append(pair[0])
            ingredient_lists.append(pair[1])
    return impact.total_impact(weights, ingredient_lists)


def user_total_impact(user_id):
    """(kg_saved, kg_co2_avoided, euros_saved) for everything this user is
    personally responsible for in a completed match -- as the host who gave
    it, or as the guest/seeker who received it. Each match counts once, even
    for the host of their own request (which can't happen) -- this is the one
    number to show for "my impact" anywhere on a profile; never add it to
    get_user_stats()'s or get_user_impact()'s own total, or a match would be
    counted twice.
    """
    weights, ingredient_lists = [], []
    for match in _completed_matches():
        post = get_post(match["post_id"])
        if post is None:
            continue
        if match["requester_id"] != user_id and post["user_id"] != user_id:
            continue
        pair = _impact_inputs_for_match(match)
        if pair:
            weights.append(pair[0])
            ingredient_lists.append(pair[1])
    return impact.total_impact(weights, ingredient_lists)


def get_connections(user_id):
    """Everyone this user has shared a completed match with, either side --
    "My Network" on the profile. One entry per other person, with how many
    times they've exchanged, how much CO2 that saved together (same
    per-match impact as user_total_impact(), just grouped by partner instead
    of summed), their last shared item, and any shared interests. Sorted by
    number of exchanges, most first.
    """
    by_other = {}
    for match in _completed_matches():
        post = get_post(match["post_id"])
        if post is None:
            continue
        owner_id, requester_id = post["user_id"], match["requester_id"]
        if owner_id == user_id:
            other_id = requester_id
        elif requester_id == user_id:
            other_id = owner_id
        else:
            continue
        if other_id == user_id:
            continue
        entry = by_other.setdefault(other_id, {
            "exchanges": 0, "weights": [], "ingredient_lists": [], "last_at": None, "last_title": None,
        })
        entry["exchanges"] += 1
        pair = _impact_inputs_for_match(match)
        if pair:
            entry["weights"].append(pair[0])
            entry["ingredient_lists"].append(pair[1])
        detail = get_post_detail(match["post_id"])
        when = (detail or {}).get("event_at") or (detail or {}).get("expiry_at") or parse_ts(match["requested_at"])
        if entry["last_at"] is None or when > entry["last_at"]:
            entry["last_at"] = when
            entry["last_title"] = post["title"]

    user = get_user(user_id)
    user_interests = {part for part in str((user or {}).get("interests") or "").split(";") if part}

    connections = []
    for other_id, entry in by_other.items():
        other = get_user(other_id)
        if other is None:
            continue
        _kg, co2_kg, _euros = impact.total_impact(entry["weights"], entry["ingredient_lists"])
        rating, rating_count = get_user_rating_stats(other_id)
        other_interests = {part for part in str(other.get("interests") or "").split(";") if part}
        distance_km = scoring.haversine_km(user["lat"], user["lng"], other["lat"], other["lng"])
        connections.append({
            "user": other,
            "exchanges": entry["exchanges"],
            "co2_kg": co2_kg,
            "rating": rating,
            "rating_count": rating_count,
            "distance_km": distance_km,
            "last_title": entry["last_title"],
            "last_at": entry["last_at"],
            "shared_interests": sorted(user_interests & other_interests),
        })
    connections.sort(key=lambda c: c["exchanges"], reverse=True)
    return connections


def get_network(user_id, max_direct=8, max_second=6):
    """The data for "My Network"'s ego-graph: `user_id` at the centre, their
    direct connections (get_connections, capped), and a few second-degree
    ones -- people a direct connection has exchanged with, who aren't the
    user and aren't already a direct connection. Deterministic: both rings
    are sorted by exchange count, so the layout is stable across runs.
    """
    direct = get_connections(user_id)[:max_direct]
    direct_ids = {c["user"]["id"] for c in direct}

    user = get_user(user_id)
    seen_second = {}
    for connector in direct:
        for candidate in get_connections(connector["user"]["id"]):
            other_id = candidate["user"]["id"]
            if other_id == user_id or other_id in direct_ids:
                continue
            # the strongest link in, if this person is reachable through more than one connector
            if other_id not in seen_second or candidate["exchanges"] > seen_second[other_id]["exchanges"]:
                distance_km = scoring.haversine_km(user["lat"], user["lng"],
                                                   candidate["user"]["lat"], candidate["user"]["lng"])
                seen_second[other_id] = {
                    "user": candidate["user"], "exchanges": candidate["exchanges"],
                    "rating": candidate["rating"], "distance_km": distance_km,
                    "via": connector["user"]["id"],
                }
    second_degree = sorted(seen_second.values(), key=lambda c: c["exchanges"], reverse=True)[:max_second]
    return {"direct": direct, "second_degree": second_degree}


# --- reviews waiting to be written, and "moments" -----------------------------

def meal_type(post_detail):
    """"lunch" or "dinner": the stored value, else read off the meal's hour."""
    stored = post_detail.get("meal_type")
    if stored in ("lunch", "dinner"):
        return stored
    return "lunch" if post_detail["event_at"].hour < 16 else "dinner"


def review_photos(review):
    return [url for url in str(review.get("photos") or "").split(";") if url]


def get_pending_reviews(user_id, now=None):
    """The user's completed, not yet reviewed matches (as guest / receiver),
    most recent first. Completed = marked done, or an accepted meal whose
    time has passed."""
    now = now or datetime.now()
    pending = []
    for match in get_matches_requested_by(user_id):
        if match["status"] not in (MATCH_ACCEPTED, MATCH_DONE):
            continue
        if get_review_for_match(match["id"], user_id):
            continue
        post = get_post_detail(match["post_id"])
        if post is None or post.get("owner") is None:
            continue
        if match["status"] == MATCH_ACCEPTED:
            if post["kind"] != KIND_MEAL or not post.get("event_at") or post["event_at"] > now:
                continue
        happened_at = post.get("event_at") or parse_ts(match.get("responded_at") or match["requested_at"])
        pending.append({"match": match, "post": post, "owner": post["owner"], "happened_at": happened_at})
    return sorted(pending, key=lambda item: item["happened_at"], reverse=True)


def get_moments(viewer_id, limit=20):
    """Reviews that say something (a comment or photos), newest first."""
    reviews = [r for r in db.get(REVIEWS) if str(r.get("comment") or "").strip() or review_photos(r)]
    reviews.sort(key=lambda r: parse_ts(r["created_at"]), reverse=True)
    likes = db.get(REVIEW_LIKES)

    moments = []
    for review in reviews[:limit]:
        match = get_match(review["match_id"])
        post = get_post_detail(match["post_id"]) if match else None
        reviewer = get_user(review["reviewer_id"])
        if post is None or reviewer is None:
            continue
        mine = [like for like in likes if str(like["review_id"]) == str(review["id"])]
        moments.append({
            "review": review, "match": match, "post": post, "reviewer": reviewer,
            "host": post["owner"], "photos": review_photos(review),
            "created_at": parse_ts(review["created_at"]), "like_count": len(mine),
            "liked": any(str(like["user_id"]) == str(viewer_id) for like in mine),
        })
    return moments


# --- chat and inbox ----------------------------------------------------------

def address_is_shared(match):
    """The exact location is only revealed once the request has been accepted."""
    return bool(match) and match["status"] in (MATCH_ACCEPTED, MATCH_DONE)


def visible_address(post_detail, match):
    """The owner's private address if this chat may show it, else ""."""
    if not address_is_shared(match):
        return ""
    return str(post_detail.get("address_private") or "").strip()


def accepted_guest_ids(post_id):
    return [str(m["requester_id"]) for m in get_matches_for_post(post_id)
            if m["status"] in (MATCH_ACCEPTED, MATCH_DONE)]


def get_inbox(user_id):
    """Everything the Messages list shows, most recently active first."""
    inbox = []
    for conversation in get_conversations_for_user(user_id):
        is_owner = str(conversation["owner_id"]) == str(user_id)
        other = get_user(conversation["seeker_id"] if is_owner else conversation["owner_id"])
        if other is None:
            continue
        post = None
        if conversation.get("match_id"):
            match = get_match(conversation["match_id"])
            post = get_post_detail(match["post_id"]) if match else None
            if post is None:
                continue
        messages = get_messages(conversation["id"])
        inbox.append({
            "conversation": conversation, "other": other, "post": post,
            "last_message": messages[-1] if messages else None,
            "last_at": parse_ts(conversation["last_message_at"]),
            "unread": get_unread_count(conversation["id"], user_id),
        })
    return inbox


# --- profile -------------------------------------------------------------------

def is_following(follower_id, followed_id):
    return bool(db.get(FOLLOWS, {"follower_id": follower_id, "followed_id": followed_id}))


def get_direct_conversation(user_a, user_b):
    pair = {str(user_a), str(user_b)}
    for conversation in get_conversations_for_user(user_a):
        if conversation.get("match_id"):
            continue
        if {str(conversation["seeker_id"]), str(conversation["owner_id"])} == pair:
            return conversation
    return None


def get_user_stats(user_id):
    """What this student has given: meals actually hosted (at least one guest),
    guests welcomed, and the CO2 saved by everything others received from them
    (same impact model as everywhere else)."""
    posts = db.get(POSTS, {"user_id": user_id})
    hosted = guests = 0
    weights, ingredient_lists = [], []
    for post in posts:
        completed = [m for m in get_matches_for_post(post["id"])
                     if m["status"] in (MATCH_ACCEPTED, MATCH_DONE)]
        if post["kind"] == KIND_MEAL and completed:
            hosted += 1
            guests += len(completed)
        for match in completed:
            pair = _impact_inputs_for_match(match)
            if pair:
                weights.append(pair[0])
                ingredient_lists.append(pair[1])
    _kg, co2, _euros = impact.total_impact(weights, ingredient_lists)
    return {"tables_hosted": hosted, "guests": guests, "co2_kg": co2}


def get_user_photos(user_id):
    """Photos from the student's own posts and from the reviews they wrote."""
    photos = []
    for post in db.get(POSTS, {"user_id": user_id}):
        photos += get_post_photos(post)
    for review in db.get(REVIEWS, {"reviewer_id": user_id}):
        photos += review_photos(review)
    # real pictures first, placeholder tiles after them
    return sorted(dict.fromkeys(photos), key=lambda url: url.startswith("assets/placeholders/"))


# --- offers ------------------------------------------------------------------

def get_post_photos(post):
    """All of a post's photos in order; older posts only have `photo_url`."""
    rows = sorted(db.get(POST_PHOTOS, {"post_id": post["id"]}), key=lambda r: int(r.get("position") or 0))
    urls = [row["url"] for row in rows]
    if not urls and post.get("photo_url"):
        urls = [post["photo_url"]]
    return urls


def offer_status(post_detail, matches, now):
    """"done" / "reserved" / "scheduled" (pick-up on a later day) / "open" / "closed"."""
    statuses = {m["status"] for m in matches}
    if MATCH_DONE in statuses and post_detail["status"] != "open":
        return "done"
    if MATCH_ACCEPTED in statuses:
        return "reserved"
    if post_detail["status"] != "open":
        return "closed"
    start = post_detail.get("pickup_start")
    if start and parse_ts(start).date() > now.date():
        return "scheduled"
    return "open"


def get_offer_board(user_id, now):
    """The user's current offers for Offer home, soonest first: everything still
    to come, plus anything with a request still waiting for an answer."""
    board = []
    for post in get_user_posts(user_id):
        matches = get_matches_for_post(post["id"])
        pending = [m for m in matches if m["status"] == MATCH_REQUESTED]
        interested = [m for m in matches if m["status"] in (MATCH_REQUESTED, MATCH_ACCEPTED, MATCH_DONE)]
        if post["kind"] == KIND_MEAL:
            when = post["event_at"]
        else:
            when = parse_ts(post.get("pickup_start") or post["expiry_at"])
        ends = post["event_at"] if post["kind"] == KIND_MEAL else parse_ts(post.get("pickup_end") or post["expiry_at"])
        upcoming = ends.date() >= now.date() and post["status"] != "closed"
        if not upcoming and not pending:
            continue
        board.append({
            "post": post, "when": when, "pending": pending, "interested": len(interested),
            "status": offer_status(post, matches, now),
            "tonight": post["kind"] == KIND_MEAL and when.date() == now.date(),
        })
    return sorted(board, key=lambda item: (not item["tonight"], item["when"]))


# --- simulated payment ---------------------------------------------------------

def post_price(post_detail):
    """Price in EUR: per seat for a meal, for the whole bag for food. 0 = free."""
    row = post_detail.get("food") or post_detail.get("meal") or {}
    return float(row.get("price_eur") or 0)


def is_paid(match):
    return str(match.get("paid") or "0") in ("1", "True")

