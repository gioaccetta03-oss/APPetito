# APPetito: matching and impact methodology

This is the honest, plain-language version of how APPetito's two headline
numbers are computed: the **match score** (0-100%) and the **impact**
tracker (kg of food saved, kg of CO2 avoided, euros saved). It exists so
anyone -- a juror, a teammate, a future contributor -- can see exactly what
assumption produced a given number, and how confident we are in it.

The code these numbers come from is in `backend/scoring.py` and
`backend/impact.py`; both are pure functions with no database access, so
every example below can be reproduced directly in a Python shell.

## Impact: kg saved, CO2 avoided, euros saved

**The counterfactual.** When a student takes a shared item instead of it
being thrown away (food) or instead of a separate meal (dinner invite), we
count the production footprint of *that specific item* as avoided -- because
the receiver didn't have to buy or cook their own. We do not claim any
further downstream effect (e.g. that the donor buys less next time).

**CO2 per kg.** Each ingredient in `data/ingredients.csv` has a
`co2_per_kg` figure, which of OWID's `ghg-per-kg-poore` chart categories it
was taken from (`pn_category`), whether that was an exact match or the
closest available category (`approximation`), and a `co2_source` note.
Every figure was downloaded directly from Our World in Data's
`ghg-per-kg-poore.csv` (Poore & Nemecek, 2018) -- not typed from memory --
and most ingredients map onto it exactly (Rice, Milk, Eggs, Tomatoes,
Cheese, Apples, Dark Chocolate, ...). Where our ingredient has no category
of its own (garlic, lentils, chickpeas, herbs, salmon, yogurt, cream,
bread/pasta/breadcrumbs as wheat products, ...), the nearest OWID category
is used instead and `approximation` is set to `1`, with the category named
in `co2_source`. Beef has two OWID figures -- "beef herd" (99.48 kgCO2e/kg)
and "dairy herd" (33.3 kgCO2e/kg, beef from culled dairy cows) -- we used
"beef herd" since most retail beef comes from dedicated beef cattle, and
said so in `co2_source`. Two ingredients (Butter, Olive Oil) are not in that
chart at all; they keep their original, clearly-flagged demo estimate
instead of a guessed number. **We never invented a figure** -- every real
number came from the actual downloaded dataset, and the two that couldn't
be found are marked `approximation` and explained, not presented as
settled.

**Weighted average, not a flat average.** A dish is rarely an even split of
its ingredients -- "a little beef and a lot of rice" should mostly reflect
rice's low footprint, not beef's high one. `post_ingredient.weight_kg`
stores each ingredient's relative share of the dish (not necessarily true
grams), and `impact.co2_per_kg_for()` weights the average by it. When a
post's ingredients have no explicit weights (e.g. equal shares, or legacy
data), every ingredient defaults to weight `1.0`, which makes the weighted
average mathematically identical to a plain average -- so "no weights
given" degrades gracefully into the simpler case rather than crashing or
guessing. The Offer form lets you set each ingredient's relative share when
creating a post (default: equal).

Worked example (the shape of the math, see `tests/test_impact.py` for the
test case): a dish with 0.1 relative parts beef (beef herd, 99.48
kgCO2/kg) and 0.9 parts rice (4.45 kgCO2/kg):

```
weighted average = (99.48 * 0.1 + 4.45 * 0.9) / (0.1 + 0.9) = 13.95 kgCO2/kg
```

versus a naive unweighted average of the two figures, 51.97 kgCO2/kg --
well over 3x. The weighting matters, and matters more the further apart
two ingredients' footprints are.

**Meals.** We count the impact of **one shared meal seat** using a flat
assumption, `KG_PER_MEAL_PORTION = 0.4 kg` (a typical portion weight,
`# TODO: replace with published value + source`), weighted by the meal's
own ingredients the same way. This is deliberately conservative: we only
count the footprint of that one portion of food, not a wider claim that the
guest would otherwise have cooked and eaten an equivalent separate meal
(which may or may not be true, and we have no way to verify). If a future
version wants to count "meals avoided elsewhere," that's a different,
larger assumption that should be stated explicitly and separately.

**Euros saved.** `EUROS_PER_KG = 4.0` is a rough estimate of average
grocery price per kg of food in a French university town, **not a cited
figure** -- it is labelled as an estimate in the code and should be treated
as one wherever it's shown.

## Matching score (0-100%)

**Diet and allergy compatibility is a hard filter, never part of the
score.** `scoring.is_compatible_with_user()` either includes a post in the
feed or excludes it entirely (`frontend/filters.py`); it's never degraded
into "a slightly lower score." We kept it this way on purpose: a dish that's
unsafe for someone's allergy shouldn't just rank lower, it shouldn't appear.

**Two weight sets, one per kind of post.** Every component is normalised to
0..1, weighted, and summed to a 0..100 score. The two sets live in
`backend/scoring.py` (`WEIGHTS_MEAL`, `WEIGHTS_FOOD`); each sums to 1, checked
by `tests/test_scoring.py::test_weights_sum_to_one`.

| Component | Meals | Food to rescue | What it measures |
|---|---|---|---|
| Distance | 25% | 33.3% | How close the owner is |
| Shared interests | 15% | not used | Overlap between the seeker's and owner's interests |
| Shared language | 10% | not used | Whether they have a language in common |
| Owner rating | 20% | 26.7% | The owner's review history, Bayesian-shrunk |
| Timing | 30% | 40% | Food: how urgent the expiry is. Meal: how soon it is |

**Why they differ.** A meal is an evening at someone's table, so what you have in
common with the host matters. Picking up food is a short hand-over: whether you
share hobbies or a language shouldn't decide which food gets rescued first. For
food we drop those two and keep the other three in the same proportions
(25 : 20 : 30), rescaled to add up to 1 -- we did not invent new priorities.

The post detail page's "Why this match?" panel shows only the components used
for that kind of post, with each row's weight and exactly how many of the final
100 points it contributed (`weight * value * 100`), so any score can be
explained live on stage.

**Distance: exponential decay, 2km scale.** Our seed data clusters most
students within about 2km of Rennes centre, with a couple of commuter
students ~9km out (Ker Lann/Bruz) to exercise the distance filter. A linear
cutoff (the previous version decayed to 0 at 10km) treats "0.5km away" and
"9km away" as almost the same on a 0-1 scale once both are "close enough."
We switched to `exp(-distance_km / 2.0)`: a ~1.4km walk still scores about
0.5, while the ~9km commuter posts are heavily discounted in the *score*
specifically (they still appear in the feed/map if within the distance
filter, and can be surfaced with the "Closest" sort).

**Owner rating: Bayesian shrinkage, not a fixed default.** The previous
version gave every owner with zero reviews a flat `0.6` rating score --
arbitrary, and unfair to a new student either way (too generous if 0.6 is
above the true average, too harsh if below it). We now shrink every rating
toward the **community's actual mean rating** (`queries.get_community_mean_rating()`),
weighted by how many reviews that owner has:

```
shrunk_rating = (prior_count * community_mean + review_count * raw_average) / (prior_count + review_count)
```

with `prior_count = 4` (equivalent to 4 "phantom" reviews at the community
average). A brand-new owner (0 reviews) gets *exactly* the community mean --
genuinely neutral. An owner with 1 review is only lightly pulled away from
it. An owner with 20+ reviews is barely shrunk at all. See
`tests/test_scoring.py::test_bayesian_rating_shrinks_new_users_to_community_mean`.

**Shared interests: overlap coefficient, not Jaccard.** Jaccard similarity
(`|A n B| / |A u B|`) penalises anyone with a long interest list: our demo
account deliberately has 8 interests (to show the Edit Profile form
meaningfully), and against someone who shares all 2 of their own interests,
Jaccard would only score `2/8 = 0.25` -- not a fair reflection of "you have
everything in common that they do." We switched to the **overlap
coefficient**, `|A n B| / min(|A|, |B|)`: matching every one of the smaller
list's interests scores `1.0` regardless of how long the other list is. See
`tests/test_scoring.py::test_overlap_coefficient_not_penalised_by_a_long_interest_list`.

**Language and timing** are unchanged from the original design (a plain
shared/not-shared indicator, and the existing expiry-urgency /
meal-soonness curves) -- we checked both against the new Rennes-area data
and found no issue worth changing.

**Sanity check.** `tests/test_scoring.py::test_nearby_compatible_rated_offer_beats_far_unrelated_one`
asserts the obvious case a jury might probe live: a nearby, highly-rated
owner who shares the seeker's interests and language must outscore a far
one with none of that, all else equal.

## Limitations, in one place

- Most CO2 figures are real, downloaded Poore & Nemecek/OWID values; the
  ones that are a category stand-in rather than an exact match are marked
  `approximation = 1` in `data/ingredients.csv`, with the category named.
  Butter and Olive Oil aren't in OWID's per-kg chart at all and keep an
  unsourced demo estimate instead -- also flagged.
- `EUROS_PER_KG` and `KG_PER_MEAL_PORTION` are rough estimates, not cited
  figures.
- The meal-impact assumption (one portion's worth, nothing more) is a
  deliberately conservative choice, not the only reasonable one.
- The Bayesian prior (`prior_count = 4`) and the distance scale (`2km`) are
  reasoned choices suited to a small demo dataset, not statistically fitted
  values -- a larger, real deployment should revisit both.
