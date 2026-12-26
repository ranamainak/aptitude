"""Evergreen Medium aptitude generators (10 rich archetypes)."""

from __future__ import annotations

import math
import random
from typing import Callable, Dict, List

from ..corpus import (
    CITIES,
    CURRENCIES,
    ITEMS_WITH_PRICES,
    ODD_ONE_OUT_GROUPS,
    PEOPLE,
    VEHICLES_TEXT,
    VENUES,
    build_question,
    format_number,
    numeric_distractors,
    sample_distinct,
)


def gen_shopping_multistep(rng: random.Random) -> Dict:
    person = rng.choice(PEOPLE)
    cur = rng.choice(CURRENCIES)
    item1, item2 = sample_distinct(ITEMS_WITH_PRICES, 2, rng)
    p1 = rng.randint(item1[1], item1[2])
    p2 = rng.randint(item2[1], item2[2])
    q1 = rng.randint(2, 5)
    q2 = rng.randint(2, 4)
    total = p1 * q1 + p2 * q2
    paid = ((total // 10) + rng.randint(2, 5)) * 10
    change = paid - total
    return build_question(
        topic="Arithmetic",
        subtopic="Multi-Step Shopping",
        question=(
            f"{person} buys {q1} {item1[0]}(s) at {cur}{p1} each and "
            f"{q2} {item2[0]}(s) at {cur}{p2} each.\n"
            f"If {person} pays with {cur}{paid}, how much change is returned?"
        ),
        correct_answer=f"{cur}{change}",
        distractors=numeric_distractors(
            change,
            rng,
            mistake_candidates=[total, paid - p1 - p2, change + p1, max(1, change - p2)],
            prefix=cur,
            min_value=0,
        ),
        explanation=f"Total cost = ({q1}×{p1}) + ({q2}×{p2}) = {cur}{total}. Change = {cur}{paid} − {cur}{total} = {cur}{change}.",
        rng=rng,
        estimated_seconds=35,
    )


def gen_percentage_discount(rng: random.Random) -> Dict:
    from ..corpus import with_article

    item_name, lo, hi = rng.choice(ITEMS_WITH_PRICES)
    cur = rng.choice(CURRENCIES)
    base = rng.randint(max(20, lo), max(60, hi)) * 2
    pct = rng.choice([5, 10, 15, 20, 25, 30, 40])
    # Ensure exact integer discount
    base = (base // 10) * 10
    if pct in (15, 25):
        base = ((base + 19) // 20) * 20
    disc = base * pct // 100
    is_markup = rng.random() < 0.35
    subject = with_article(item_name, capitalize=True)
    if is_markup:
        final_price = base + disc
        question = f"{subject} costs {cur}{base}. Its price increases by {pct}%.\nWhat is the new price?"
        exp = f"{pct}% of {cur}{base} is {cur}{disc}. New price = {base} + {disc} = {cur}{final_price}."
    else:
        final_price = base - disc
        question = f"{subject} is marked at {cur}{base} with a {pct}% discount.\nWhat is the sale price?"
        exp = f"Discount = {pct}% of {cur}{base} = {cur}{disc}. Sale price = {base} − {disc} = {cur}{final_price}."
    return build_question(
        topic="Percentages",
        subtopic="Discount & Markup",
        question=question,
        correct_answer=f"{cur}{final_price}",
        distractors=numeric_distractors(
            final_price,
            rng,
            mistake_candidates=[disc, base + disc if not is_markup else base - disc, final_price + 5],
            prefix=cur,
            min_value=1,
        ),
        explanation=exp,
        rng=rng,
        estimated_seconds=30,
    )


def gen_ratio_sharing(rng: random.Random) -> Dict:
    p1, p2 = sample_distinct(PEOPLE, 2, rng)
    r1 = rng.randint(2, 7)
    r2 = rng.randint(2, 7)
    while r1 == r2 or math.gcd(r1, r2) != 1:
        r2 = rng.randint(2, 8)
    unit = rng.randint(8, 35)
    total = (r1 + r2) * unit
    ask_first = rng.choice([True, False])
    target_name = p1 if ask_first else p2
    ans = (r1 if ask_first else r2) * unit
    other = (r2 if ask_first else r1) * unit
    cur = rng.choice(CURRENCIES)
    return build_question(
        topic="Ratios",
        subtopic="Ratio Sharing",
        question=f"{p1} and {p2} share {cur}{total} in the ratio {r1}:{r2}.\nHow much does {target_name} receive?",
        correct_answer=f"{cur}{ans}",
        distractors=numeric_distractors(
            ans,
            rng,
            mistake_candidates=[other, total // 2, unit * abs(r1 - r2), ans + unit],
            prefix=cur,
            min_value=1,
        ),
        explanation=f"Total parts = {r1}+{r2} = {r1+r2}. One part = {total}/{r1+r2} = {cur}{unit}. {target_name}'s share = {cur}{ans}.",
        rng=rng,
        estimated_seconds=30,
    )


def gen_speed_distance_time(rng: random.Random) -> Dict:
    from ..corpus import with_article

    city_a, city_b = sample_distinct(CITIES, 2, rng)
    vehicle = rng.choice(VEHICLES_TEXT)
    veh_subj = with_article(vehicle, capitalize=True)
    speed = rng.choice([24, 30, 36, 40, 45, 50, 60, 72, 80, 90])
    hours = rng.choice([2, 3, 4, 5, 6])
    dist = speed * hours
    mode = rng.choice(["dist", "time", "speed"])
    if mode == "dist":
        q = f"{veh_subj} travels from {city_a} to {city_b} at {speed}\u00A0km/h for {hours} hours.\nWhat distance does it cover?"
        ans, suf = dist, " km"
        mistakes = [speed + hours, dist + speed, dist // 2]
        exp = f"Distance = Speed × Time = {speed} × {hours} = {dist} km."
    elif mode == "time":
        q = f"{veh_subj} covers {dist} km between {city_a} and {city_b} at {speed}\u00A0km/h.\nHow many hours does the trip take?"
        ans, suf = hours, " hrs"
        mistakes = [hours + 1, hours + 2, max(1, hours - 1)]
        exp = f"Time = Distance / Speed = {dist} / {speed} = {hours} hours."
    else:
        q = f"{veh_subj} covers {dist} km from {city_a} to {city_b} in {hours} hours.\nWhat is its average speed?"
        ans, suf = speed, " km/h"
        mistakes = [speed + 10, max(5, speed - 10), dist // (hours + 1)]
        exp = f"Speed = Distance / Time = {dist} / {hours} = {speed} km/h."
    return build_question(
        topic="Motion",
        subtopic="Speed Distance Time",
        question=q,
        correct_answer=format_number(ans, suffix=suf),
        distractors=numeric_distractors(ans, rng, mistake_candidates=mistakes, suffix=suf, min_value=1),
        explanation=exp,
        rng=rng,
        estimated_seconds=28,
    )


def gen_average_problem(rng: random.Random) -> Dict:
    person = rng.choice(PEOPLE)
    n = rng.choice([4, 5, 6])
    scores = [70, 75, 80, 85, 90][: n - 1]
    target_avg = 78
    needed = target_avg * n - sum(scores)
    for _ in range(30):
        cand_scores = [rng.randint(58, 94) for _ in range(n - 1)]
        cand_avg = rng.randint(68, 86)
        cand_needed = cand_avg * n - sum(cand_scores)
        if 35 <= cand_needed <= 100:
            scores, target_avg, needed = cand_scores, cand_avg, cand_needed
            break
    listed = ", ".join(str(s) for s in scores)
    return build_question(
        topic="Statistics",
        subtopic="Missing Value for Mean",
        question=f"{person}'s first {n - 1} quiz scores are: {listed}.\nWhat score is needed on test {n} to average exactly {target_avg}?",
        correct_answer=str(needed),
        distractors=numeric_distractors(needed, rng, mistake_candidates=[target_avg, needed + 5, max(1, needed - 5)], min_value=0, max_value=100),
        explanation=f"Required sum = {n} × {target_avg} = {n * target_avg}. Current sum = {sum(scores)}. Needed = {n * target_avg} − {sum(scores)} = {needed}.",
        rng=rng,
        estimated_seconds=35,
    )


def gen_number_series(rng: random.Random) -> Dict:
    kind = rng.choice(["geometric", "squares", "diff_step", "alternating"])
    if kind == "geometric":
        start = rng.randint(2, 6)
        r = rng.choice([2, 3])
        seq = [start * (r ** i) for i in range(5)]
        ans = seq[4]
        shown = ", ".join(str(x) for x in seq[:4])
        exp = f"Each term is multiplied by {r}: {seq[3]} × {r} = {ans}."
    elif kind == "squares":
        k = rng.randint(2, 9)
        offset = rng.randint(-3, 5)
        seq = [(k + i) ** 2 + offset for i in range(5)]
        ans = seq[4]
        shown = ", ".join(str(x) for x in seq[:4])
        exp = f"Terms follow n² {'+' if offset >= 0 else '−'} {abs(offset)} starting at n={k}: ({k+4})² + ({offset}) = {ans}."
    elif kind == "diff_step":
        a = rng.randint(3, 18)
        d = rng.randint(2, 5)
        seq = [a]
        for i in range(4):
            seq.append(seq[-1] + d * (i + 1))
        ans = seq[4]
        shown = ", ".join(str(x) for x in seq[:4])
        exp = f"Differences grow by {d} each step ({d}, {2*d}, {3*d}, {4*d}): {seq[3]} + {4*d} = {ans}."
    else:
        a = rng.randint(5, 20)
        up = rng.randint(5, 11)
        down = rng.randint(2, 4)
        seq = [a]
        for i in range(4):
            seq.append(seq[-1] + up if i % 2 == 0 else seq[-1] - down)
        ans = seq[4]
        shown = ", ".join(str(x) for x in seq[:4])
        exp = f"Rule alternates +{up}, −{down}: {seq[3]} − {down} = {ans}."
    return build_question(
        topic="Number Series",
        subtopic=kind.replace("_", " ").title(),
        question=f"Find the next term in the series:\n\n{shown},  ___",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, min_value=1),
        explanation=exp,
        rng=rng,
        estimated_seconds=32,
    )


def gen_direction_turns(rng: random.Random) -> Dict:
    dirs = ["North", "East", "South", "West"]
    start_idx = rng.randint(0, 3)
    person = rng.choice(PEOPLE)
    turns = [rng.choice([("right (90°)", 1), ("left (90°)", -1), ("about-face (180°)", 2)]) for _ in range(rng.choice([2, 3]))]
    idx = start_idx
    for _, step in turns:
        idx = (idx + step) % 4
    ans = dirs[idx]
    turn_desc = ", then turns ".join(t[0] for t in turns)
    return build_question(
        topic="Directions",
        subtopic="Compass & Turns",
        question=f"{person} starts facing {dirs[start_idx]}.\n{person} turns {turn_desc}.\nWhich direction is {person} facing now?",
        correct_answer=ans,
        distractors=[d for d in dirs if d != ans],
        explanation=f"Starting at {dirs[start_idx]} and applying the turns step by step leads to {ans}.",
        rng=rng,
        estimated_seconds=25,
    )


def gen_caesar_coding(rng: random.Random) -> Dict:
    words = ["LOGIC", "BRAIN", "SMART", "LIGHT", "CLOCK", "PLANT", "TRAIN", "CLOUD", "SOLAR", "RIVER", "WATER", "SPACE", "FRAME", "SCALE", "POINT"]
    word1, word2 = sample_distinct(words, 2, rng)
    shift = rng.choice([1, 2, 3, -1, -2])

    def encode(w: str) -> str:
        return "".join(chr((ord(ch) - 65 + shift) % 26 + 65) for ch in w)

    code1 = encode(word1)
    ans = encode(word2)
    fake_shifts = [s for s in (-3, -2, -1, 1, 2, 3, 4) if s != shift]
    rng.shuffle(fake_shifts)
    distractors = []
    for fs in fake_shifts:
        cand = "".join(chr((ord(ch) - 65 + fs) % 26 + 65) for ch in word2)
        if cand != ans and cand not in distractors:
            distractors.append(cand)
        if len(distractors) == 3:
            break
    direction = "forward" if shift > 0 else "backward"
    return build_question(
        topic="Coding",
        subtopic="Letter Shift Cipher",
        question=f"In a secret code, {word1} is written as {code1}.\nHow is {word2} written in the same code?",
        correct_answer=ans,
        distractors=distractors,
        explanation=f"Each letter shifts {abs(shift)} place(s) {direction} in the alphabet, turning {word2} into {ans}.",
        rng=rng,
        estimated_seconds=35,
    )


def gen_age_problem(rng: random.Random) -> Dict:
    p1, p2 = sample_distinct(PEOPLE, 2, rng)
    k = rng.choice([2, 3, 4])
    years = rng.randint(2, 8)
    younger_now = rng.randint(5, 18)
    older_now = younger_now * k
    future_older = older_now + years
    future_younger = younger_now + years
    return build_question(
        topic="Algebra",
        subtopic="Age Word Problem",
        question=f"{p1} is currently {k} times as old as {p2}.\nIn {years} years, {p1} will be {future_older} years old.\nHow old is {p2} right now?",
        correct_answer=f"{younger_now} yrs",
        distractors=numeric_distractors(
            younger_now,
            rng,
            mistake_candidates=[future_younger, older_now, younger_now + 2],
            suffix=" yrs",
            min_value=1,
        ),
        explanation=f"{p1} is currently {future_older} − {years} = {older_now}. Dividing by {k} gives {p2}'s age as {younger_now} years.",
        rng=rng,
        estimated_seconds=30,
    )


def gen_ranking_or_odd_word(rng: random.Random) -> Dict:
    if rng.random() < 0.55:
        person = rng.choice(PEOPLE)
        venue = rng.choice(VENUES)
        total = rng.randint(18, 60)
        from_front = rng.randint(4, total - 4)
        from_back = total - from_front + 1
        return build_question(
            topic="Ordering",
            subtopic="Queue Ranking",
            question=f"In a line at the {venue}, {person} is {from_front}th from the front and {from_back}th from the back.\nHow many people are in the line?",
            correct_answer=str(total),
            distractors=numeric_distractors(total, rng, mistake_candidates=[total + 1, total - 1, total + 2], min_value=5),
            explanation=f"Total = (Position from front + Position from back) − 1 = {from_front} + {from_back} − 1 = {total}.",
            rng=rng,
            estimated_seconds=25,
        )
    label, in_group, outsiders = rng.choice(ODD_ONE_OUT_GROUPS)
    members = sample_distinct(in_group, 3, rng)
    odd = rng.choice(outsiders)
    return build_question(
        topic="Classification",
        subtopic="Odd One Out",
        question=f"Choose the odd one out from the four terms:",
        correct_answer=odd,
        distractors=members,
        explanation=f"{', '.join(members)} are all {label}, whereas {odd} is not.",
        rng=rng,
        estimated_seconds=22,
    )


def gen_pythagoras_direction(rng: random.Random) -> Dict:
    person = rng.choice(PEOPLE)
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]
    a, b, c = rng.choice(triples)
    scale = rng.choice([1, 2, 3, 4])
    leg1, leg2, hyp = a * scale, b * scale, c * scale
    d1 = rng.choice(["North", "South"])
    d2 = rng.choice(["East", "West"])
    unit = rng.choice(["m", "km"])
    return build_question(
        topic="Directions",
        subtopic="Pythagoras Distance (NTSE)",
        question=f"{person} walks {leg1} {unit} {d1}, then turns and walks {leg2} {unit} {d2}.\nWhat is the shortest straight-line distance back to the start?",
        correct_answer=f"{hyp} {unit}",
        distractors=numeric_distractors(hyp, rng, mistake_candidates=[leg1 + leg2, abs(leg1 - leg2), hyp + scale], suffix=f" {unit}", min_value=1),
        explanation=f"By Pythagoras' theorem: √({leg1}² + {leg2}²) = √{leg1*leg1 + leg2*leg2} = {hyp} {unit}.",
        rng=rng,
        estimated_seconds=35,
    )


def gen_direct_blood_relations(rng: random.Random) -> Dict:
    from ..corpus import PEOPLE_FEMALE, PEOPLE_MALE

    m1, m2 = sample_distinct(PEOPLE_MALE, 2, rng)
    f1, f2 = sample_distinct(PEOPLE_FEMALE, 2, rng)
    p2 = rng.choice([m2, f2])
    # Ensure p1, p2, p3 are strictly distinct and gender-matched to every stated role
    f_pool = [n for n in PEOPLE_FEMALE if n != p2]
    m_pool = [n for n in PEOPLE_MALE if n != p2]
    p1_f = rng.choice(f_pool)
    p1_m = rng.choice(m_pool)
    p3_f = rng.choice([n for n in f_pool if n != p1_f])
    p3_m = rng.choice([n for n in m_pool if n != p1_m])
    m_pair = sample_distinct(m_pool, 2, rng)
    f_pair = sample_distinct(f_pool, 2, rng)

    templates = [
        (f"{p1_f} is {p2}'s mother. {p3_m} is {p1_f}'s brother.\nHow is {p3_m} related to {p2}?", "Maternal Uncle", ("Paternal Uncle", "Grandfather", "Brother"), f"{p3_m} is the brother of {p2}'s mother, so {p3_m} is the maternal uncle."),
        (f"{p1_m} is {p2}'s father. {p3_f} is {p1_m}'s sister.\nHow is {p3_f} related to {p2}?", "Paternal Aunt", ("Maternal Aunt", "Mother", "Sister"), f"{p3_f} is the sister of {p2}'s father, so {p3_f} is the paternal aunt."),
        (f"{p1_f} is {p2}'s mother. {p3_m} is {p1_f}'s father.\nHow is {p3_m} related to {p2}?", "Maternal Grandfather", ("Uncle", "Father", "Brother"), f"{p3_m} is the father of {p2}'s mother, making {p3_m} the maternal grandfather."),
        (f"{p1_m} is {p2}'s father. {p3_f} is {p1_m}'s mother.\nHow is {p3_f} related to {p2}?", "Paternal Grandmother", ("Aunt", "Sister", "Mother"), f"{p3_f} is the mother of {p2}'s father, making {p3_f} the paternal grandmother."),
        (f"{m_pair[0]} and {m_pair[1]} are brothers. {f1} is {m_pair[0]}'s daughter.\nHow is {f1} related to {m_pair[1]}?", "Niece", ("Sister", "Cousin", "Aunt"), f"{f1} is the daughter of {m_pair[1]}'s brother, so {f1} is {m_pair[1]}'s niece."),
        (f"{f_pair[0]} and {f_pair[1]} are sisters. {m1} is {f_pair[0]}'s son.\nHow is {m1} related to {f_pair[1]}?", "Nephew", ("Brother", "Cousin", "Uncle"), f"{m1} is the son of {f_pair[1]}'s sister, so {m1} is {f_pair[1]}'s nephew."),
        (f"{p1_m} is {p2}'s uncle. {p3_m} is {p1_m}'s son.\nHow is {p3_m} related to {p2}?", "Cousin", ("Brother", "Nephew", "Uncle"), "The child of one's uncle is a cousin."),
        (f"{f1} is married to {m1}. {m2} is {m1}'s brother.\nHow is {m2} related to {f1}?", "Brother-in-law", ("Cousin", "Uncle", "Son"), "A spouse's brother is a brother-in-law."),
    ]
    q_text, ans, dists, exp = rng.choice(templates)
    return build_question(
        topic="Blood Relations",
        subtopic="Family Tree (NTSE)",
        question=q_text,
        correct_answer=ans,
        distractors=list(dists),
        explanation=exp,
        rng=rng,
        estimated_seconds=28,
    )


def gen_alphanumeric_series(rng: random.Random) -> Dict:
    if rng.random() < 0.5:
        start = rng.randint(0, 14)
        step = rng.choice([1, 2])
        terms = [f"{chr(65 + start + i * step)}{chr(90 - (start + i * step))}" for i in range(5)]
        ans = terms[4]
        shown = ",  ".join(terms[:4])
        dists = [
            f"{chr(65 + start + 4 * step)}{chr(90 - (start + 4 * step) - 1)}",
            f"{chr(65 + (start + 4 * step + 1) % 26)}{chr(90 - (start + 4 * step))}",
            f"{chr(65 + (start + 4 * step + 2) % 26)}{chr(90 - (start + 4 * step + 2) % 26)}",
        ]
        exp = f"First letters advance by +{step} and second letters are their reverse-alphabet partners (A↔Z, B↔Y, ...), giving {ans}."
    else:
        l_start = rng.randint(0, 12)
        l_step = rng.choice([2, 3])
        n_start = rng.randint(1, 10)
        n_step = rng.choice([3, 4, 5])
        terms = [f"{chr(65 + l_start + i * l_step)}{n_start + i * n_step}" for i in range(5)]
        ans = terms[4]
        shown = ",  ".join(terms[:4])
        dists = [
            f"{chr(65 + l_start + 4 * l_step)}{n_start + 4 * n_step + 1}",
            f"{chr(65 + l_start + 4 * l_step + 1)}{n_start + 4 * n_step}",
            f"{chr(65 + l_start + 4 * l_step)}{n_start + 3 * n_step}",
        ]
        exp = f"Letters jump by +{l_step} and numbers increase by +{n_step}, so the next term is {ans}."
    return build_question(
        topic="Alphanumeric Series",
        subtopic="NTSE MAT Pairs",
        question=f"Find the next term in the series:\n\n{shown},  ___",
        correct_answer=ans,
        distractors=dists,
        explanation=exp,
        rng=rng,
        estimated_seconds=28,
    )


def gen_hcf_lcm_word(rng: random.Random) -> Dict:
    if rng.random() < 0.55:
        a, b = rng.choice([(4, 6), (6, 8), (6, 9), (8, 12), (9, 12), (10, 15), (12, 15), (12, 18), (15, 20), (14, 21)])
        l_val = math.lcm(a, b)
        item = rng.choice(["traffic lights flash", "school bells ring", "fountain jets pulse", "warning beacons blink"])
        return build_question(
            topic="Number System",
            subtopic="LCM Applications",
            question=f"Two {item} every {a} seconds and {b} seconds respectively.\nIf they start together, after how many seconds will they next happen together?",
            correct_answer=f"{l_val} sec",
            distractors=numeric_distractors(l_val, rng, mistake_candidates=[a + b, a * b, math.gcd(a, b)], suffix=" sec", min_value=2),
            explanation=f"LCM({a}, {b}) = {l_val} seconds.",
            rng=rng,
            estimated_seconds=30,
        )
    factor = rng.choice([4, 6, 8, 9, 12, 15])
    x, y = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (5, 7)])
    a, b = factor * x, factor * y
    g_val = math.gcd(a, b)
    return build_question(
        topic="Number System",
        subtopic="HCF Applications",
        question=f"Two ropes are {a} cm and {b} cm long.\nWhat is the GREATEST equal length into which both ropes can be cut with nothing left over?",
        correct_answer=f"{g_val} cm",
        distractors=numeric_distractors(g_val, rng, mistake_candidates=[g_val * 2, max(1, g_val // 2), abs(a - b)], suffix=" cm", min_value=1),
        explanation=f"HCF({a}, {b}) = {g_val} cm.",
        rng=rng,
        estimated_seconds=30,
    )


def gen_mensuration_2d_3d(rng: random.Random) -> Dict:
    mode = rng.choice(["rect_area", "rect_perim", "tri_area", "cube_vol"])
    if mode == "rect_area":
        l = rng.randint(8, 28)
        w = rng.randint(4, l - 2)
        ans = l * w
        return build_question(
            topic="Mensuration",
            subtopic="Rectangle Area",
            question=f"A rectangular garden measures {l} m by {w} m.\nWhat is its area?",
            correct_answer=f"{ans} m²",
            distractors=numeric_distractors(ans, rng, mistake_candidates=[2 * (l + w), l + w, ans + l], suffix=" m²", min_value=4),
            explanation=f"Area = length × width = {l} × {w} = {ans} m².",
            rng=rng,
            estimated_seconds=22,
        )
    if mode == "rect_perim":
        l = rng.randint(10, 30)
        w = rng.randint(5, l - 2)
        ans = 2 * (l + w)
        return build_question(
            topic="Mensuration",
            subtopic="Rectangle Perimeter",
            question=f"A rectangular frame is {l} cm long and {w} cm wide.\nHow much trim is needed to go all the way around its perimeter?",
            correct_answer=f"{ans} cm",
            distractors=numeric_distractors(ans, rng, mistake_candidates=[l + w, l * w, ans + w], suffix=" cm", min_value=4),
            explanation=f"Perimeter = 2 × ({l} + {w}) = {ans} cm.",
            rng=rng,
            estimated_seconds=22,
        )
    if mode == "tri_area":
        base = rng.choice([6, 8, 10, 12, 14, 16, 18, 20, 24])
        height = rng.randint(5, 18)
        ans = (base * height) // 2
        return build_question(
            topic="Mensuration",
            subtopic="Triangle Area",
            question=f"A triangle has base {base} cm and height {height} cm.\nFind its area.",
            correct_answer=f"{ans} cm²",
            distractors=numeric_distractors(ans, rng, mistake_candidates=[base * height, base + height, ans + base], suffix=" cm²", min_value=4),
            explanation=f"Area = ½ × base × height = ½ × {base} × {height} = {ans} cm².",
            rng=rng,
            estimated_seconds=24,
        )
    side = rng.randint(3, 9)
    ans = side ** 3
    return build_question(
        topic="Mensuration",
        subtopic="Cube Volume",
        question=f"What is the volume of a cube with edge length {side} cm?",
        correct_answer=f"{ans} cm³",
        distractors=numeric_distractors(ans, rng, mistake_candidates=[6 * side * side, side * side, 4 * side], suffix=" cm³", min_value=1),
        explanation=f"Volume = side³ = {side}³ = {ans} cm³.",
        rng=rng,
        estimated_seconds=22,
    )


GENERATORS: List[Callable[[random.Random], Dict]] = [
    gen_shopping_multistep,
    gen_percentage_discount,
    gen_ratio_sharing,
    gen_speed_distance_time,
    gen_average_problem,
    gen_number_series,
    gen_direction_turns,
    gen_caesar_coding,
    gen_age_problem,
    gen_ranking_or_odd_word,
    gen_pythagoras_direction,
    gen_direct_blood_relations,
    gen_alphanumeric_series,
    gen_hcf_lcm_word,
    gen_mensuration_2d_3d,
]
