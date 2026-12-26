"""Evergreen Expert olympiad/CAT-level generators (10 rich archetypes)."""

from __future__ import annotations

import datetime
import itertools
import math
import random
from fractions import Fraction
from typing import Callable, Dict, List

from ..corpus import (
    DAYS_OF_WEEK,
    PEOPLE,
    build_question,
    format_number,
    fraction_distractors,
    numeric_distractors,
    sample_distinct,
)


def gen_alternating_work(rng: random.Random) -> Dict:
    p1, p2 = sample_distinct(PEOPLE, 2, rng)
    a, b = rng.choice([(10, 15), (12, 18), (8, 12), (9, 18), (12, 24), (10, 20), (15, 20), (14, 21)])
    # Simulate day-by-day exact completion
    rem = Fraction(1, 1)
    days = 0
    while rem > 0 and days < 100:
        rate = Fraction(1, a) if days % 2 == 0 else Fraction(1, b)
        if rem <= rate:
            exact = days + rem / rate
            break
        rem -= rate
        days += 1
    else:
        exact = Fraction(days, 1)
    if exact.denominator == 1:
        ans = f"{exact.numerator} days"
        dists = numeric_distractors(exact.numerator, rng, mistake_candidates=[exact.numerator + 1, exact.numerator - 1, (a + b) // 2], suffix=" days", min_value=1)
    else:
        val = float(exact)
        ans = format_number(val, decimals=2, suffix=" days")
        dists = numeric_distractors(val, rng, mistake_candidates=[val + 0.5, val - 0.5, val + 1], suffix=" days", decimals=2, min_value=1)
    return build_question(
        topic="Time & Work",
        subtopic="Alternating Days",
        question=f"{p1} can finish a job in {a} days and {p2} in {b} days.\nThey work on alternating days, with {p1} starting on Day 1.\nIn how many days is the job completed?",
        correct_answer=ans,
        distractors=dists,
        explanation=f"Each 2-day cycle completes 1/{a} + 1/{b} = {Fraction(1, a) + Fraction(1, b)}. Simulating the final partial day yields {ans}.",
        rng=rng,
        estimated_seconds=75,
    )


def gen_bayes_urn(rng: random.Random) -> Dict:
    r1, b1 = rng.randint(2, 6), rng.randint(2, 6)
    r2, b2 = rng.randint(2, 6), rng.randint(2, 6)
    while r1 * (r2 + b2) == r2 * (r1 + b1):
        r2 = rng.randint(2, 7)
    p_red_1 = Fraction(r1, r1 + b1)
    p_red_2 = Fraction(r2, r2 + b2)
    post = p_red_1 / (p_red_1 + p_red_2)
    ans = f"{post.numerator}/{post.denominator}"
    return build_question(
        topic="Probability",
        subtopic="Bayes Theorem",
        question=f"Urn A has {r1} red and {b1} blue balls. Urn B has {r2} red and {b2} blue balls.\nAn urn is picked uniformly at random and one ball drawn is RED.\nWhat is the probability it came from Urn A?",
        correct_answer=ans,
        distractors=fraction_distractors(post.numerator, post.denominator, rng),
        explanation=f"By Bayes' rule: P(A|R) = P(R|A) / [P(R|A) + P(R|B)] = ({p_red_1}) / ({p_red_1} + {p_red_2}) = {ans}.",
        rng=rng,
        estimated_seconds=90,
    )


def gen_stars_and_bars(rng: random.Random) -> Dict:
    k = rng.choice([3, 4])
    lower = rng.choice([0, 1, 2])
    total = rng.randint(k * lower + 3, k * lower + 8)
    rem = total - k * lower
    ans = math.comb(rem + k - 1, k - 1)
    cond = "non-negative" if lower == 0 else f"≥ {lower}"
    return build_question(
        topic="Combinatorics",
        subtopic="Stars & Bars",
        question=f"How many integer solutions exist for\nx₁ + ... + x_{k} = {total} where each variable is {cond}?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[math.comb(total + k - 1, k - 1), math.comb(max(k, rem), k - 1), ans + k], min_value=1),
        explanation=f"After assigning {lower} to each of the {k} variables, distribute {rem} units: C({rem}+{k}−1, {k}−1) = {ans}.",
        rng=rng,
        estimated_seconds=80,
    )


def gen_second_order_series(rng: random.Random) -> Dict:
    a0 = rng.randint(1, 10)
    b = rng.randint(1, 5)
    c = rng.randint(2, 4)
    # Quadratic sequence: a(n) = c*n^2 + b*n + a0
    seq = [c * (n ** 2) + b * n + a0 for n in range(1, 7)]
    ans = seq[5]
    shown = ", ".join(str(x) for x in seq[:5])
    diffs = [seq[i + 1] - seq[i] for i in range(4)]
    return build_question(
        topic="Number Series",
        subtopic="Second-Order Differences",
        question=f"Identify the next term:\n\n{shown},  ___",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[ans - 2 * c, ans + 2 * c, seq[4] + diffs[-1]], min_value=1),
        explanation=f"First differences are {diffs}, increasing by a constant +{2*c}. Next difference = {diffs[-1]+2*c}, giving {seq[4]} + {diffs[-1]+2*c} = {ans}.",
        rng=rng,
        estimated_seconds=65,
    )


def gen_modular_power(rng: random.Random) -> Dict:
    base = rng.randint(3, 19)
    mod = rng.choice([5, 7, 9, 11, 13])
    while math.gcd(base, mod) != 1:
        base += 1
    exp_val = rng.randint(23, 189)
    ans = pow(base, exp_val, mod)
    return build_question(
        topic="Number Theory",
        subtopic="Modular Exponentiation",
        question=f"What is the remainder when {base}^{exp_val} is divided by {mod}?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, min_value=0, max_value=mod - 1),
        explanation=f"Using modular exponentiation (Euler's/Fermat's cycle mod {mod}), {base}^{exp_val} ≡ {ans} (mod {mod}).",
        rng=rng,
        estimated_seconds=75,
    )


def gen_data_sufficiency(rng: random.Random) -> Dict:
    x = rng.randint(3, 14)
    y = rng.randint(3, 14)
    while x == y:
        y = rng.randint(3, 14)
    options_all = [
        "Statement I alone is sufficient",
        "Statement II alone is sufficient",
        "Both I and II together are required",
        "Even together, they are insufficient",
    ]
    kind = rng.choice(["both_needed", "stmt1_only", "insufficient"])
    if kind == "both_needed":
        q = (
            "What is the exact value of x?\n\n"
            f"Statement I: x + y = {x + y}\n"
            f"Statement II: x − y = {x - y}"
        )
        ans = "Both I and II together are required"
        exp = f"Either equation alone leaves infinitely many pairs, but solving together uniquely gives x = {x}, y = {y}."
    elif kind == "stmt1_only":
        c = rng.randint(2, 5)
        q = (
            "What is the exact value of x?\n\n"
            f"Statement I: {c}x = {c * x}\n"
            f"Statement II: x > {max(1, x - 3)}"
        )
        ans = "Statement I alone is sufficient"
        exp = f"Statement I uniquely solves to x = {x}. Statement II only gives a lower bound."
    else:
        q = (
            "What is the exact value of x (real number)?\n\n"
            f"Statement I: x² = {x * x}\n"
            f"Statement II: |x| = {x}"
        )
        ans = "Even together, they are insufficient"
        exp = f"Both statements allow x = +{x} OR x = −{x}, so the exact value cannot be uniquely determined."
    return build_question(
        topic="Data Sufficiency",
        subtopic="Statement Logic",
        question=q,
        correct_answer=ans,
        distractors=[o for o in options_all if o != ans],
        explanation=exp,
        rng=rng,
        estimated_seconds=70,
    )


def gen_venn_3set(rng: random.Random) -> Dict:
    # Construct from disjoint regions so every count is 100% consistent
    only_a = rng.randint(8, 22)
    only_b = rng.randint(8, 22)
    only_c = rng.randint(8, 22)
    ab_only = rng.randint(4, 10)
    bc_only = rng.randint(4, 10)
    ac_only = rng.randint(4, 10)
    all_three = rng.randint(3, 8)
    neither = rng.randint(5, 15)
    total = only_a + only_b + only_c + ab_only + bc_only + ac_only + all_three + neither
    n_a = only_a + ab_only + ac_only + all_three
    n_b = only_b + ab_only + bc_only + all_three
    n_c = only_c + ac_only + bc_only + all_three
    n_ab = ab_only + all_three
    n_bc = bc_only + all_three
    n_ac = ac_only + all_three
    return build_question(
        topic="Set Theory",
        subtopic="3-Set Venn Diagram",
        question=(
            f"In a survey of {total} people:\n"
            f"• {n_a} like Coffee, {n_b} like Tea, {n_c} like Juice\n"
            f"• {n_ab} like Coffee & Tea, {n_bc} like Tea & Juice, {n_ac} like Coffee & Juice\n"
            f"• {all_three} like all three.\n\n"
            "How many like NONE of the three?"
        ),
        correct_answer=str(neither),
        distractors=numeric_distractors(neither, rng, mistake_candidates=[neither + all_three, max(1, neither - all_three), total - (n_a + n_b + n_c) if total > n_a + n_b + n_c else neither + 4], min_value=0),
        explanation=(
            f"Union = ({n_a}+{n_b}+{n_c}) − ({n_ab}+{n_bc}+{n_ac}) + {all_three} = {total - neither}. "
            f"None = {total} − {total - neither} = {neither}."
        ),
        rng=rng,
        estimated_seconds=95,
    )


def gen_clock_angle_or_calendar(rng: random.Random) -> Dict:
    if rng.random() < 0.55:
        hour = rng.randint(1, 12)
        minute = rng.choice([10, 12, 15, 20, 24, 25, 30, 35, 40, 45, 50])
        h_angle = (hour % 12) * 30 + minute * 0.5
        m_angle = minute * 6
        diff = abs(h_angle - m_angle)
        angle = min(diff, 360.0 - diff)
        dec = 0 if abs(angle - round(angle)) < 1e-9 else 1
        return build_question(
            topic="Clocks & Calendars",
            subtopic="Clock Hand Angle",
            question=f"What is the smaller angle between the hour and minute hands of an analog clock at {hour}:{minute:02d}?",
            correct_answer=format_number(angle, decimals=dec, suffix="°"),
            distractors=numeric_distractors(angle, rng, mistake_candidates=[abs(h_angle - m_angle) if diff > 180 else angle + 15, angle + 30, max(5, angle - 15)], suffix="°", decimals=dec, min_value=0, max_value=180),
            explanation=f"Hour hand = {h_angle:g}°, minute hand = {m_angle:g}°. Smaller angle = min(|{h_angle:g}−{m_angle:g}|, 360−diff) = {angle:g}°.",
            rng=rng,
            estimated_seconds=60,
        )
    year = rng.randint(1990, 2035)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    d = datetime.date(year, month, day)
    ans = DAYS_OF_WEEK[d.weekday()]
    dists = sample_distinct([w for w in DAYS_OF_WEEK if w != ans], 3, rng)
    return build_question(
        topic="Clocks & Calendars",
        subtopic="Day of Week",
        question=f"What day of the week falls on {d.strftime('%B %d, %Y')}?",
        correct_answer=ans,
        distractors=dists,
        explanation=f"Counting odd days using the Gregorian calendar ({year} is {'a leap' if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 'not a leap'} year) gives {ans}.",
        rng=rng,
        estimated_seconds=85,
    )


def gen_mixture_replacement(rng: random.Random) -> Dict:
    vol = rng.choice([40, 50, 60, 80, 100])
    removed = rng.choice([x for x in (8, 10, 12, 16, 20, 25) if x < vol // 2])
    steps = rng.choice([2, 3])
    remaining = Fraction(vol, 1) * (Fraction(vol - removed, vol) ** steps)
    val = float(remaining)
    dec = 0 if abs(val - round(val)) < 1e-9 else 2
    ans_str = format_number(val, decimals=dec, suffix=" L")
    return build_question(
        topic="Quantitative Finance",
        subtopic="Iterative Dilution",
        question=f"A vessel holds {vol} L of pure milk.\n{removed} L is drawn out and replaced with water. This entire operation is done {steps} times in total.\nHow much milk remains?",
        correct_answer=ans_str,
        distractors=numeric_distractors(val, rng, mistake_candidates=[max(1, vol - steps * removed), val + removed / 2], suffix=" L", decimals=dec, min_value=1),
        explanation=f"Remaining milk = {vol} × (1 − {removed}/{vol})^{steps} = {ans_str}.",
        rng=rng,
        estimated_seconds=70,
    )


def gen_constraint_ordering(rng: random.Random) -> Dict:
    names = sample_distinct(PEOPLE, 4, rng)
    # Use a guaranteed unique ordering via direct inequalities + fixed endpoint
    order = names[:]
    rng.shuffle(order)
    a, b, c, d = order  # highest to lowest
    clues = [
        f"{a} finished ahead of {b}.",
        f"{b} finished ahead of {c}.",
        f"{c} finished ahead of {d}.",
        f"{d} did NOT finish in 1st or 2nd place.",
    ]
    rng.shuffle(clues)
    # Verify uniqueness by brute-force permutation search
    valid_orders = []
    for perm in itertools.permutations(names):
        if perm.index(a) < perm.index(b) < perm.index(c) < perm.index(d):
            valid_orders.append(perm)
    assert len(valid_orders) == 1
    rank_idx = rng.choice([0, 1, 2, 3])
    ordinals = ["1st", "2nd", "3rd", "4th"]
    ans = valid_orders[0][rank_idx]
    return build_question(
        topic="Logic Puzzles",
        subtopic="Constraint Ranking",
        question=(
            f"Four competitors ({', '.join(sorted(names))}) finished a race in distinct positions:\n"
            + "\n".join(f"• {cl}" for cl in clues)
            + f"\n\nWho finished in {ordinals[rank_idx]} place?"
        ),
        correct_answer=ans,
        distractors=[n for n in names if n != ans],
        explanation=f"Combining all constraints yields the unique ranking: {' > '.join(valid_orders[0])}. So {ans} is {ordinals[rank_idx]}.",
        rng=rng,
        estimated_seconds=55,
    )


def gen_painted_cube(rng: random.Random) -> Dict:
    n = rng.randint(3, 10)
    kind = rng.choice(["zero", "one", "two", "three"])
    color = rng.choice(["red", "blue", "green", "yellow", "black"])
    if kind == "three":
        ans = 8
        label = "EXACTLY 3 faces"
        mistakes = [12, 6, 4]
        exp = "Only the 8 corner cubes ever have 3 painted faces (regardless of N ≥ 2)."
    elif kind == "two":
        ans = 12 * (n - 2)
        label = "EXACTLY 2 faces"
        mistakes = [12 * n, 6 * (n - 2) ** 2, 8 * (n - 2)]
        exp = f"2-face painted cubes lie along the 12 edges excluding corners: 12 × ({n} − 2) = {ans}."
    elif kind == "one":
        ans = 6 * ((n - 2) ** 2)
        label = "EXACTLY 1 face"
        mistakes = [6 * n * n, 12 * (n - 2), (n - 2) ** 3]
        exp = f"1-face painted cubes lie inside each of the 6 faces: 6 × ({n} − 2)² = {ans}."
    else:
        ans = (n - 2) ** 3
        label = "NO face (0 faces)"
        mistakes = [n ** 3 - 8, 6 * ((n - 2) ** 2), max(1, (n - 1) ** 3)]
        exp = f"Unpainted inner cubes form an ({n} − 2)³ core = {n-2}³ = {ans}."
    return build_question(
        topic="Spatial Reasoning",
        subtopic="Painted Cube Cuts (CSAT)",
        question=f"A solid {n}×{n}×{n} cube is painted {color} on all outer faces and cut into {n**3} identical 1×1×1 unit cubes.\nHow many unit cubes have {label} painted?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=mistakes, min_value=1),
        explanation=exp,
        rng=rng,
        estimated_seconds=60,
    )


def gen_number_system_csat(rng: random.Random) -> Dict:
    mode = rng.choice(["unit_digit", "trailing_zeros", "lcm_rem"])
    if mode == "unit_digit":
        base = rng.randint(12, 98)
        while base % 10 in (0, 1, 5, 6):
            base = rng.randint(12, 98)
        exp_val = rng.randint(21, 199)
        ans = pow(base, exp_val, 10)
        dists = numeric_distractors(ans, rng, min_value=0, max_value=9)
        return build_question(
            topic="Number System",
            subtopic="Unit Digit (CSAT)",
            question=f"What is the units digit of {base}^{exp_val}?",
            correct_answer=str(ans),
            distractors=dists,
            explanation=f"Using cyclicity of {base % 10} modulo 10 with exponent {exp_val} gives units digit {ans}.",
            rng=rng,
            estimated_seconds=55,
        )
    if mode == "trailing_zeros":
        n = rng.randint(25, 185)
        zeros = 0
        p = 5
        while p <= n:
            zeros += n // p
            p *= 5
        return build_question(
            topic="Number System",
            subtopic="Trailing Zeros in N! (CSAT)",
            question=f"How many trailing zeros appear at the end of {n}! (factorial of {n})?",
            correct_answer=str(zeros),
            distractors=numeric_distractors(zeros, rng, mistake_candidates=[n // 5, zeros + 2, max(1, zeros - 2)], min_value=1),
            explanation=f"Count factors of 5: ⌊{n}/5⌋ + ⌊{n}/25⌋ + ⌊{n}/125⌋ = {zeros} trailing zeros.",
            rng=rng,
            estimated_seconds=55,
        )
    d1, d2, d3 = rng.choice([(6, 8, 12), (8, 12, 15), (9, 12, 18), (10, 15, 20), (12, 15, 18), (12, 16, 24)])
    rem = rng.randint(2, min(d1, d2, d3) - 1)
    l_val = math.lcm(d1, d2, d3)
    ans = l_val + rem
    return build_question(
        topic="Number System",
        subtopic="LCM Remainder (CSAT)",
        question=f"Find the smallest positive integer greater than {max(d1, d2, d3)} that leaves a remainder of {rem} when divided by {d1}, {d2}, and {d3}.",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[l_val, l_val - rem, ans + d1], min_value=1),
        explanation=f"LCM({d1}, {d2}, {d3}) = {l_val}. Adding common remainder {rem} gives {ans}.",
        rng=rng,
        estimated_seconds=65,
    )


def gen_csat_critical_reasoning(rng: random.Random) -> Dict:
    from ..corpus import CITIES

    city = rng.choice(CITIES)
    scenarios = [
        (
            f"Rule in {city}: Every project receiving a green-belt grant must submit an annual water audit.\nFact: Project Helios did NOT submit an annual water audit.",
            "Project Helios did not receive a green-belt grant",
            (
                "Project Helios received a partial grant",
                "All water audits guarantee grant approval",
                "No project in the city received a grant",
            ),
            "By modus tollens (if P then Q; not Q ⇒ not P), Project Helios could not have received the grant.",
        ),
        (
            f"Policy in {city}: If a transit corridor is electrified, its particulate emissions fall by at least 20%.\nFact: Corridor B's particulate emissions did NOT fall by 20%.",
            "Corridor B has not been electrified",
            (
                "Corridor B will close next year",
                "Only Corridor B uses electricity",
                "All emissions rose across the city",
            ),
            "The contrapositive holds strictly: without the ≥20% drop, electrification has not occurred.",
        ),
        (
            f"Report from {city}: Only applicants scoring above 75 in screening advance to the panel interview.\nFact: One applicant advanced to the panel interview.",
            "That applicant scored above 75 in screening",
            (
                "Every applicant scoring above 75 was hired",
                "No applicant scored below 75",
                "The interview has no further criteria",
            ),
            "'Only if P does Q' means Q ⇒ P. Advancing guarantees scoring above 75, nothing more.",
        ),
        (
            f"Finding in {city}: Whenever hospital wait times drop below 20 min, patient satisfaction exceeds 85%.\nFact: Patient satisfaction reached 90% in District West.",
            "No certain conclusion about wait times follows",
            (
                "Wait times definitely dropped below 20 min",
                "Wait times must exceed 40 min",
                "No other factor affects satisfaction",
            ),
            "Concluding P from Q (affirming the consequent) is invalid—other factors could raise satisfaction.",
        ),
    ]
    premise, ans, dists, exp = rng.choice(scenarios)
    return build_question(
        topic="Critical Reasoning",
        subtopic="CSAT / UCAT Deduction",
        question=f"{premise}\n\nWhich conclusion strictly follows?",
        correct_answer=ans,
        distractors=list(dists),
        explanation=exp,
        rng=rng,
        estimated_seconds=70,
    )


def gen_csat_di_caselet(rng: random.Random) -> Dict:
    from ..corpus import COMPANIES

    comp = rng.choice(COMPANIES)
    share_a = rng.choice([20, 25, 30, 40, 60])
    share_b = 100 - share_a
    growth_a = rng.choice([10, 15, 20, 25, 30])
    growth_b = rng.choice([-10, -5, 5, 10, 15, 20])
    weighted = (share_a * growth_a + share_b * growth_b) / 100.0
    dec = 0 if abs(weighted - round(weighted)) < 1e-9 else 1
    return build_question(
        topic="Data Interpretation",
        subtopic="CSAT Weighted Growth Caselet",
        question=(
            f"At {comp}, Division A generates {share_a}% of total revenue and Division B generates {share_b}%.\n"
            f"Next year, Division A grows by {growth_a}% while Division B changes by {growth_b}%.\n"
            "What is the net percentage change in total company revenue?"
        ),
        correct_answer=format_number(weighted, decimals=dec, suffix="%"),
        distractors=numeric_distractors(weighted, rng, allow_negative=True, mistake_candidates=[(growth_a + growth_b) / 2, growth_a + growth_b, weighted + 2.5], suffix="%", decimals=dec),
        explanation=f"Weighted % change = ({share_a}×{growth_a} + {share_b}×({growth_b})) / 100 = {weighted:g}%.",
        rng=rng,
        estimated_seconds=70,
    )


def gen_circular_track_races(rng: random.Random) -> Dict:
    p1, p2 = sample_distinct(PEOPLE, 2, rng)
    track = rng.choice([240, 300, 360, 400, 480, 600])
    mode = rng.choice(["opposite", "same", "start_point"])
    if mode == "opposite":
        v1 = rng.randint(4, 9)
        v2 = rng.randint(2, 8)
        while track % (v1 + v2) != 0:
            v2 = rng.randint(2, 11)
        t = track // (v1 + v2)
        return build_question(
            topic="Motion",
            subtopic="Circular Track (Opposite)",
            question=f"{p1} ({v1} m/s) and {p2} ({v2} m/s) start together on a {track} m circular track running in OPPOSITE directions.\nAfter how many seconds do they first meet?",
            correct_answer=f"{t} sec",
            distractors=numeric_distractors(t, rng, mistake_candidates=[track // max(1, abs(v1 - v2)) if v1 != v2 else t + 10, t + 5, max(1, t - 5)], suffix=" sec", min_value=1),
            explanation=f"Relative speed = {v1} + {v2} = {v1+v2} m/s. First meet = {track}/{v1+v2} = {t} sec.",
            rng=rng,
            estimated_seconds=55,
        )
    if mode == "same":
        v1 = rng.randint(7, 14)
        diff = rng.choice([2, 3, 4, 5, 6])
        while track % diff != 0:
            diff = rng.choice([2, 3, 4, 5])
        v2 = v1 - diff
        t = track // diff
        return build_question(
            topic="Motion",
            subtopic="Circular Track (Same Dir)",
            question=f"{p1} ({v1} m/s) and {p2} ({v2} m/s) start together on a {track} m circular track running in the SAME direction.\nAfter how many seconds does {p1} first lap {p2}?",
            correct_answer=f"{t} sec",
            distractors=numeric_distractors(t, rng, mistake_candidates=[track // (v1 + v2), t + 10, max(5, t - 10)], suffix=" sec", min_value=1),
            explanation=f"Relative speed = {v1} − {v2} = {diff} m/s. First lap = {track}/{diff} = {t} sec.",
            rng=rng,
            estimated_seconds=60,
        )
    # Meeting back at the starting point
    v1, v2 = rng.choice([(4, 6), (5, 6), (6, 8), (6, 10), (8, 12), (10, 12)])
    t1 = Fraction(track, v1)
    t2 = Fraction(track, v2)
    # lcm of fractions a/b and c/d = lcm(a, c) / gcd(b, d)
    lcm_num = math.lcm(t1.numerator, t2.numerator)
    gcd_den = math.gcd(t1.denominator, t2.denominator)
    ans_frac = Fraction(lcm_num, gcd_den)
    ans_val = int(ans_frac) if ans_frac.denominator == 1 else float(ans_frac)
    dec = 0 if ans_frac.denominator == 1 else 1
    return build_question(
        topic="Motion",
        subtopic="Circular Track (Start Point)",
        question=f"{p1} ({v1} m/s) and {p2} ({v2} m/s) start simultaneously from point S on a {track} m circular track.\nAfter how many seconds will they FIRST meet again back at point S?",
        correct_answer=format_number(ans_val, decimals=dec, suffix=" sec"),
        distractors=numeric_distractors(ans_val, rng, mistake_candidates=[ans_val + 20, max(5, ans_val // 2), track // math.gcd(v1, v2)], suffix=" sec", decimals=dec, min_value=1),
        explanation=f"Lap times are {t1} s and {t2} s. LCM = {format_number(ans_val, decimals=dec, suffix=' sec')}.",
        rng=rng,
        estimated_seconds=70,
    )


GENERATORS: List[Callable[[random.Random], Dict]] = [
    gen_alternating_work,
    gen_bayes_urn,
    gen_stars_and_bars,
    gen_second_order_series,
    gen_modular_power,
    gen_data_sufficiency,
    gen_venn_3set,
    gen_clock_angle_or_calendar,
    gen_mixture_replacement,
    gen_constraint_ordering,
    gen_painted_cube,
    gen_number_system_csat,
    gen_csat_critical_reasoning,
    gen_csat_di_caselet,
    gen_circular_track_races,
]
