"""Evergreen Hard competitive-aptitude generators (10 rich archetypes)."""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Callable, Dict, List

from ..corpus import (
    CITIES,
    CURRENCIES,
    PEOPLE,
    build_question,
    format_number,
    fraction_distractors,
    numeric_distractors,
    ratio_distractors,
    sample_distinct,
)


def gen_time_and_work(rng: random.Random) -> Dict:
    p1, p2 = sample_distinct(PEOPLE, 2, rng)
    pairs = [(12, 24), (10, 15), (12, 20), (15, 30), (18, 36), (20, 30), (16, 48), (12, 18), (14, 21), (24, 40)]
    a, b = rng.choice(pairs)
    combined = Fraction(1, a) + Fraction(1, b)
    together = Fraction(1, 1) / combined
    mode = rng.choice(["together", "leave_early"])
    if mode == "together" or together.denominator != 1:
        if together.denominator == 1:
            ans_str = f"{together.numerator} days"
            dists = numeric_distractors(together.numerator, rng, mistake_candidates=[a + b, (a + b) // 2, abs(a - b)], suffix=" days", min_value=1)
        else:
            ans_val = float(together)
            ans_str = format_number(ans_val, decimals=2, suffix=" days")
            dists = numeric_distractors(ans_val, rng, mistake_candidates=[(a + b) / 2, a - 1], suffix=" days", decimals=2, min_value=1)
        return build_question(
            topic="Time & Work",
            subtopic="Combined Rate",
            question=f"{p1} can complete a project in {a} days, and {p2} can complete it in {b} days.\nWorking together, how long will they take?",
            correct_answer=ans_str,
            distractors=dists,
            explanation=f"Combined daily rate = 1/{a} + 1/{b} = {combined}. Total time = {ans_str}.",
            rng=rng,
            estimated_seconds=45,
        )
    # p1 works for d days alone, then both finish
    work_together_days = rng.randint(2, max(2, together.numerator - 2))
    rem = Fraction(1, 1) - combined * work_together_days
    solo_days = rem * a
    if solo_days.denominator != 1 or solo_days <= 0:
        solo_days = Fraction(4, 1)
        rem = solo_days / a
    solo = int(solo_days)
    total_days = solo + work_together_days
    # Recompute exact phrasing using clean integers
    done_frac = Fraction(work_together_days, 1) * combined
    p2_days = (Fraction(1, 1) - done_frac) * b
    if p2_days.denominator != 1 or p2_days <= 0:
        ans_val = int(together)
        return build_question(
            topic="Time & Work",
            subtopic="Combined Rate",
            question=f"{p1} takes {a} days and {p2} takes {b} days to finish a job.\nHow many days will they need working together?",
            correct_answer=f"{ans_val} days",
            distractors=numeric_distractors(ans_val, rng, mistake_candidates=[a - b, (a + b) // 2], suffix=" days", min_value=1),
            explanation=f"1/{a} + 1/{b} = 1/{ans_val}, so together they finish in {ans_val} days.",
            rng=rng,
            estimated_seconds=45,
        )
    ans = int(p2_days)
    return build_question(
        topic="Time & Work",
        subtopic="Partial Collaboration",
        question=f"{p1} finishes a task in {a} days and {p2} in {b} days.\nThey work together for {work_together_days} days, then {p1} leaves.\nHow many MORE days does {p2} need to finish?",
        correct_answer=f"{ans} days",
        distractors=numeric_distractors(ans, rng, mistake_candidates=[ans + work_together_days, ans + 2, max(1, ans - 2)], suffix=" days", min_value=1),
        explanation=f"In {work_together_days} days together they finish {done_frac} of the work. Remaining {1 - done_frac} at rate 1/{b}/day takes {ans} days.",
        rng=rng,
        estimated_seconds=60,
    )


def gen_successive_discount_or_profit(rng: random.Random) -> Dict:
    cur = rng.choice(CURRENCIES)
    if rng.random() < 0.55:
        d1 = rng.choice([10, 15, 20, 25, 30])
        d2 = rng.choice([10, 20, 25, 30])
        eff = d1 + d2 - (d1 * d2) / 100.0
        dec = 0 if abs(eff - round(eff)) < 1e-9 else 1
        return build_question(
            topic="Commercial Math",
            subtopic="Successive Discounts",
            question=f"A retailer offers two successive discounts of {d1}% and {d2}%.\nWhat single equivalent discount percentage matches them?",
            correct_answer=format_number(eff, decimals=dec, suffix="%"),
            distractors=numeric_distractors(eff, rng, mistake_candidates=[d1 + d2, d1 + d2 - 5, max(5, d1 - d2)], suffix="%", decimals=dec, min_value=1, max_value=95),
            explanation=f"Effective discount = d1 + d2 − (d1×d2)/100 = {d1} + {d2} − {(d1*d2)/100:g} = {eff:g}%.",
            rng=rng,
            estimated_seconds=40,
        )
    cp = rng.choice([200, 250, 400, 500, 600, 800, 1000, 1200])
    profit_pct = rng.choice([10, 15, 20, 25, 30])
    sp = cp * (100 + profit_pct) // 100
    return build_question(
        topic="Commercial Math",
        subtopic="Cost & Selling Price",
        question=f"An item is sold for {cur}{sp} at a profit of {profit_pct}%.\nWhat was its original cost price?",
        correct_answer=f"{cur}{cp}",
        distractors=numeric_distractors(cp, rng, mistake_candidates=[sp - sp * profit_pct // 100, cp + 50, max(10, cp - 50)], prefix=cur, min_value=10),
        explanation=f"CP = SP / (1 + {profit_pct}/100) = {sp} / {1 + profit_pct/100:g} = {cur}{cp}.",
        rng=rng,
        estimated_seconds=45,
    )


def gen_si_ci_difference(rng: random.Random) -> Dict:
    cur = rng.choice(CURRENCIES)
    rate = rng.choice([5, 8, 10, 12, 15, 20])
    # Choose principal divisible by 10000/gcd so CI-SI for 2 years is an exact integer
    principal = rng.choice([1000, 2000, 2500, 4000, 5000, 8000, 10000, 15000, 20000])
    diff = principal * (rate ** 2) / 10000.0
    while abs(diff - round(diff)) > 1e-9:
        principal *= 2
        diff = principal * (rate ** 2) / 10000.0
    diff_int = int(round(diff))
    si = principal * rate * 2 // 100
    return build_question(
        topic="Finance",
        subtopic="SI vs CI (2 Years)",
        question=f"On a principal of {cur}{principal} at {rate}% annual rate for 2 years,\nwhat is the difference between Compound Interest (compounded annually) and Simple Interest?",
        correct_answer=f"{cur}{diff_int}",
        distractors=numeric_distractors(diff_int, rng, mistake_candidates=[diff_int * 2, si, max(1, diff_int // 2)], prefix=cur, min_value=1),
        explanation=f"For 2 years, CI − SI = P × (R/100)² = {principal} × ({rate}/100)² = {cur}{diff_int}.",
        rng=rng,
        estimated_seconds=50,
    )


def gen_relative_speed(rng: random.Random) -> Dict:
    if rng.random() < 0.55:
        length_train = rng.choice([120, 150, 180, 200, 240, 250, 300])
        speed_ms = rng.choice([10, 12, 15, 20, 25, 30])
        speed_kmh = speed_ms * 18 // 5
        time_s = rng.randint(10, 35)
        total_len = speed_ms * time_s
        while total_len <= length_train + 60:
            time_s += 3
            total_len = speed_ms * time_s
        length_plat = total_len - length_train
        ans = time_s
        return build_question(
            topic="Motion",
            subtopic="Train Crossing Platform",
            question=f"A {length_train} m train travels at {speed_kmh} km/h.\nHow many seconds does it take to completely cross a {length_plat} m platform?",
            correct_answer=f"{ans} sec",
            distractors=numeric_distractors(ans, rng, mistake_candidates=[length_train // speed_ms, length_plat // speed_ms, ans + 5], suffix=" sec", min_value=1),
            explanation=f"Speed = {speed_kmh}×(5/18) = {speed_ms} m/s. Total distance = {length_train}+{length_plat} = {total_len} m. Time = {total_len}/{speed_ms} = {ans} sec.",
            rng=rng,
            estimated_seconds=55,
        )
    boat = rng.randint(10, 24)
    stream = rng.randint(2, min(6, boat - 4))
    down = boat + stream
    up = boat - stream
    t = rng.choice([2, 3, 4])
    dist_down = down * t
    return build_question(
        topic="Motion",
        subtopic="Boats & Streams",
        question=f"A boat travels {dist_down} km downstream in {t} hours.\nIf the river current is {stream} km/h, what is the boat's speed upstream?",
        correct_answer=f"{up} km/h",
        distractors=numeric_distractors(up, rng, mistake_candidates=[boat, down, max(1, boat - 2 * stream - 2)], suffix=" km/h", min_value=1),
        explanation=f"Downstream speed = {dist_down}/{t} = {down} km/h. Still-water speed = {down}−{stream} = {boat} km/h. Upstream = {boat}−{stream} = {up} km/h.",
        rng=rng,
        estimated_seconds=50,
    )


def gen_mixture_alligation(rng: random.Random) -> Dict:
    c1 = rng.choice([10, 15, 20, 25, 30])
    c2 = rng.choice([45, 50, 60, 65, 70, 75])
    target = rng.randint(c1 + 5, c2 - 5)
    part1 = c2 - target
    part2 = target - c1
    g = math.gcd(part1, part2)
    r1, r2 = part1 // g, part2 // g
    return build_question(
        topic="Mixtures",
        subtopic="Alligation Ratio",
        question=f"In what ratio must a {c1}% acid solution be mixed with a {c2}% acid solution to obtain a {target}% acid solution?",
        correct_answer=f"{r1}:{r2}",
        distractors=ratio_distractors(r1, r2, rng),
        explanation=f"By alligation, ratio = ({c2}−{target}) : ({target}−{c1}) = {part1}:{part2} = {r1}:{r2}.",
        rng=rng,
        estimated_seconds=50,
    )


def gen_combinatorics(rng: random.Random) -> Dict:
    from ..corpus import COMPANIES, DEPARTMENTS, VENUES

    mode = rng.choice(["comb", "linear", "perm"])
    if mode == "comb":
        n = rng.randint(6, 14)
        k = rng.choice([2, 3, 4])
        ans = math.comb(n, k)
        org = rng.choice(COMPANIES)
        dept = rng.choice(DEPARTMENTS)
        role = rng.choice(["committee", "review panel", "task force", "delegation", "jury"])
        return build_question(
            topic="Combinatorics",
            subtopic="Combinations",
            question=f"At {org}, {n} candidates from {dept} apply for a {role} of {k} people (order does not matter).\nIn how many different ways can it be formed?",
            correct_answer=str(ans),
            distractors=numeric_distractors(ans, rng, mistake_candidates=[math.perm(n, k), n * k, ans + n], min_value=2),
            explanation=f"C({n}, {k}) = {n}!/({k}!·{n-k}!) = {ans}.",
            rng=rng,
            estimated_seconds=45,
        )
    if mode == "perm":
        n = rng.randint(5, 9)
        k = rng.choice([2, 3])
        ans = math.perm(n, k)
        venue = rng.choice(VENUES)
        awards = {2: "1st and 2nd prizes", 3: "gold, silver, and bronze medals"}[k]
        return build_question(
            topic="Combinatorics",
            subtopic="Ordered Selections",
            question=f"{n} finalists compete at the {venue}.\nIn how many distinct ways can {awards} be awarded?",
            correct_answer=str(ans),
            distractors=numeric_distractors(ans, rng, mistake_candidates=[math.comb(n, k), n ** k, ans + n], min_value=4),
            explanation=f"Order matters: P({n}, {k}) = {n}!/({n-k}!) = {ans}.",
            rng=rng,
            estimated_seconds=45,
        )
    n = rng.randint(4, 7)
    ans = math.factorial(n)
    item = rng.choice(["distinct books", "framed paintings", "labeled folders", "ceramic trophies", "color tiles"])
    return build_question(
        topic="Combinatorics",
        subtopic="Linear Arrangements",
        question=f"In how many distinct ways can {n} {item} be arranged in a single row on display?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[ans // 2, n * n, ans // n], min_value=4),
        explanation=f"Number of permutations of {n} distinct items is {n}! = {ans}.",
        rng=rng,
        estimated_seconds=35,
    )


def gen_probability(rng: random.Random) -> Dict:
    if rng.random() < 0.55:
        r = rng.randint(3, 6)
        b = rng.randint(2, 6)
        g = rng.randint(2, 5)
        total = r + b + g
        target_name, target_cnt = rng.choice([("red", r), ("blue", b), ("green", g)])
        # Probability both drawn without replacement are target color
        prob = Fraction(target_cnt, total) * Fraction(target_cnt - 1, total - 1)
        ans = f"{prob.numerator}/{prob.denominator}"
        return build_question(
            topic="Probability",
            subtopic="Without Replacement",
            question=f"A bag has {r} red, {b} blue, and {g} green balls.\nTwo balls are drawn at random without replacement.\nWhat is the probability both are {target_name}?",
            correct_answer=ans,
            distractors=fraction_distractors(prob.numerator, prob.denominator, rng),
            explanation=f"P = ({target_cnt}/{total}) × ({target_cnt-1}/{total-1}) = {ans}.",
            rng=rng,
            estimated_seconds=55,
        )
    # Two dice sum >= threshold
    thresh = rng.choice([8, 9, 10])
    favorable = sum(1 for d1 in range(1, 7) for d2 in range(1, 7) if d1 + d2 >= thresh)
    prob = Fraction(favorable, 36)
    ans = f"{prob.numerator}/{prob.denominator}"
    return build_question(
        topic="Probability",
        subtopic="Two Dice",
        question=f"Two fair six-sided dice are rolled together.\nWhat is the probability that their sum is at least {thresh}?",
        correct_answer=ans,
        distractors=fraction_distractors(prob.numerator, prob.denominator, rng),
        explanation=f"There are {favorable} favorable outcomes out of 36 total pairs, reducing to {ans}.",
        rng=rng,
        estimated_seconds=45,
    )


def gen_linear_seating(rng: random.Random) -> Dict:
    names = sample_distinct(PEOPLE, 5, rng)
    # Secret true left-to-right order
    order = names[:]
    rng.shuffle(order)
    a, b, c, d, e = order
    clues = [
        f"{a} sits at the far left end.",
        f"{c} sits directly in the middle.",
        f"{b} sits immediately to the right of {a}.",
        f"{e} sits at the far right end.",
    ]
    ask_pos = rng.choice([(1, "2nd from left"), (3, "2nd from right"), (2, "in the middle")])
    ans = order[ask_pos[0]]
    return build_question(
        topic="Logical Deduction",
        subtopic="Linear Seating",
        question=(
            f"Five friends ({', '.join(sorted(names))}) sit in a single row left-to-right:\n"
            + "\n".join(f"• {cl}" for cl in clues)
            + f"\n\nWho sits {ask_pos[1]}?"
        ),
        correct_answer=ans,
        distractors=[x for x in names if x != ans][:3],
        explanation=f"From the clues, the unique order left-to-right is: {' - '.join(order)}. So {ans} sits {ask_pos[1]}.",
        rng=rng,
        estimated_seconds=50,
    )


def gen_syllogism(rng: random.Random) -> Dict:
    sets = [
        ("architects", "designers", "planners"),
        ("metals", "conductors", "solids"),
        ("novels", "books", "publications"),
        ("roses", "flowers", "plants"),
        ("sparrows", "birds", "vertebrates"),
        ("squares", "rectangles", "polygons"),
        ("doctors", "graduates", "professionals"),
        ("sedans", "cars", "vehicles"),
    ]
    x, y, z = rng.choice(sets)
    template = rng.choice(["all_all", "some_no", "all_no"])
    options_bank = [
        "Only I follows",
        "Only II follows",
        "Both I and II follow",
        "Neither I nor II follows",
    ]
    if template == "all_all":
        q = (
            f"Statements:\n1. All {x} are {y}.\n2. All {y} are {z}.\n\n"
            f"Conclusions:\nI. All {x} are {z}.\nII. All {z} are {x}."
        )
        ans = "Only I follows"
        exp = f"{x} ⊆ {y} ⊆ {z} guarantees All {x} are {z} (I), but the reverse (II) does not necessarily hold."
    elif template == "all_no":
        q = (
            f"Statements:\n1. All {x} are {y}.\n2. No {y} are {z}.\n\n"
            f"Conclusions:\nI. No {x} are {z}.\nII. Some {z} are {x}."
        )
        ans = "Only I follows"
        exp = f"Since {x} is wholly inside {y} and {y} is disjoint from {z}, no {x} can be {z}."
    else:
        q = (
            f"Statements:\n1. Some {x} are {y}.\n2. No {y} are {z}.\n\n"
            f"Conclusions:\nI. All {x} are {z}.\nII. Some {x} are not {z}."
        )
        ans = "Only II follows"
        exp = f"The {x} that are {y} cannot be {z}, so Some {x} are not {z} (II). Thus I is impossible."
    return build_question(
        topic="Syllogisms",
        subtopic="Two-Premise Deduction",
        question=q,
        correct_answer=ans,
        distractors=[o for o in options_bank if o != ans],
        explanation=exp,
        rng=rng,
        estimated_seconds=50,
    )


def gen_coded_operator(rng: random.Random) -> Dict:
    a = rng.randint(4, 15)
    b = rng.randint(2, 9)
    c = rng.randint(2, 6)
    k = rng.randint(1, 5)
    # Define operator a ★ b = a*b + k*(a - b)
    op = rng.choice(["★", "◆", "⊕"])
    rule = rng.choice(["mul_add", "sq_diff", "double_plus"])
    if rule == "mul_add":
        val = a * b + k * c
        q = f"If x {op} y = x×y + {k}, evaluate:\n({a} {op} {b}) + {c}"
        ans = a * b + k + c
        exp = f"({a} {op} {b}) = {a}×{b} + {k} = {a*b+k}. Adding {c} gives {ans}."
    elif rule == "sq_diff":
        x = rng.randint(6, 14)
        y = rng.randint(2, x - 2)
        ans = x * x - y * y
        q = f"If x {op} y = x² − y², what is the value of {x} {op} {y}?"
        exp = f"{x}² − {y}² = {x*x} − {y*y} = {ans}."
    else:
        ans = 2 * (a + b) - c
        q = f"Define x {op} y = 2(x + y).\nWhat is ({a} {op} {b}) − {c}?"
        exp = f"{a} {op} {b} = 2({a}+{b}) = {2*(a+b)}. Subtracting {c} gives {ans}."
    return build_question(
        topic="Verbal Reasoning",
        subtopic="Coded Operators",
        question=q,
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, mistake_candidates=[ans + k, ans + b, max(1, ans - c)], min_value=1),
        explanation=exp,
        rng=rng,
        estimated_seconds=40,
    )


def gen_assertion_reason(rng: random.Random) -> Dict:
    options = [
        "Both A and R are true, and R explains A",
        "Both A and R are true, but R does not explain A",
        "A is true, but R is false",
        "A is false, but R is true",
    ]
    # Tuple: (assertion, reason, correct_index, explanation)
    bank = [
        ("The square root of 2 cannot be written as p/q with integers p, q (q≠0).", "No integer square is equal to twice another integer square.", 0, "That prime-factor parity contradiction is the classic proof that √2 is irrational."),
        ("A triangle with sides 3, 4, and 5 is right-angled.", "3² + 4² equals 5².", 0, "By the converse of Pythagoras' theorem, 9 + 16 = 25 confirms a right angle."),
        ("The sum of the interior angles of a hexagon is 720°.", "An n-sided polygon has interior angle sum (n − 2) × 180°.", 0, "Setting n = 6 gives (6 − 2) × 180° = 720° directly."),
        ("Increasing a price by 20% and then decreasing it by 20% lowers the price.", "The 20% decrease is applied to the larger, already-increased price.", 0, "1.2 × 0.8 = 0.96, because 20% of 120 is 24, larger than 20."),
        ("The number 1 is neither prime nor composite.", "A prime number must have exactly two distinct positive divisors.", 0, "1 has only one positive divisor, so it fails the definition of prime."),
        ("Water boils at 100°C at standard sea-level pressure.", "At sea level, atmospheric pressure is 1 atm.", 1, "Both statements are true, though 1 atm alone doesn't explain the hydrogen-bonding energy required for boiling."),
        ("Every square is a rectangle.", "Every prime number greater than 2 is odd.", 1, "Both statements are mathematically true, but unrelated."),
        ("The probability of rolling a 7 on one standard die is 0.", "The median of {2, 4, 6} is 4.", 1, "Both statements are true facts, but R has nothing to do with A."),
        ("Human red blood cells lack a nucleus at maturity.", "Enzymes act as biological catalysts.", 1, "Both facts are true in biology, yet unrelated."),
        ("The area of a circle doubles when its radius doubles.", "Area of a circle is proportional to r².", 3, "When radius doubles, area becomes 4× larger (not 2×), because A = πr²."),
        ("All prime numbers are odd.", "2 is the smallest prime number.", 3, "A is false because 2 is an even prime; R is true."),
        ("The product of two negative numbers is negative.", "Multiplying by −1 reverses sign on the number line.", 3, "A is false (negative × negative = positive); R is true."),
        ("A leap year always occurs every 4 years without exception.", "Century years not divisible by 400 (like 1900) are not leap years.", 3, "A is false because of the 400-year rule stated accurately in R."),
        ("The sum of angles in a Euclidean triangle is 180°.", "A triangle can have two obtuse angles.", 2, "A is true, while R is false because two obtuse angles already exceed 180°."),
        ("Sound travels faster in steel than in air.", "Sound waves cannot travel through solids.", 2, "A is true (tighter particle coupling), while R is completely false."),
        ("A fair coin flipped twice has probability 1/4 of giving two heads.", "The two coin flips are dependent events.", 2, "A is true (½ × ½ = ¼), while R is false because flips are independent."),
        ("Human arteries generally carry blood away from the heart.", "Capillaries have thick muscular walls to pump blood.", 2, "A is true, whereas capillaries are actually single-cell thin for exchange."),
        ("Every integer divisible by 6 is divisible by both 2 and 3.", "6 = 2 × 3, where 2 and 3 are coprime.", 0, "Being coprime means divisibility by 6 is equivalent to divisibility by both 2 and 3."),
        ("Doubling the edge length of a cube makes its volume 8 times larger.", "Volume of a cube scales as edge length cubed (s³).", 0, "(2s)³ = 8s³, directly explaining A."),
        ("If x² = 25, then x must equal 5.", "Both 5² and (−5)² equal 25.", 3, "A is false since x can also be −5; R correctly states why."),
    ]
    a_text, r_text, idx, exp = rng.choice(bank)
    correct = options[idx]
    return build_question(
        topic="Assertion & Reason",
        subtopic="NEET / CUET Format",
        question=f"Assertion (A): {a_text}\n\nReason (R): {r_text}",
        correct_answer=correct,
        distractors=[o for o in options if o != correct],
        explanation=exp,
        rng=rng,
        estimated_seconds=45,
    )


def gen_data_interpretation_table(rng: random.Random) -> Dict:
    from ..corpus import DEPARTMENTS

    depts = sample_distinct(DEPARTMENTS, 4, rng)
    q1_vals = [rng.randint(4, 16) * 10 for _ in range(4)]
    q2_vals = [v + rng.choice([-20, -10, 10, 20, 30, 40]) for v in q1_vals]
    table_lines = "\n".join(f"{d[:10]:<10} | Q1: {a:>3} | Q2: {b:>3}" for d, a, b in zip(depts, q1_vals, q2_vals))
    mode = rng.choice(["share", "growth", "ratio"])
    if mode == "share":
        total_q2 = sum(q2_vals)
        pick = rng.randint(0, 3)
        pct = round(q2_vals[pick] * 100.0 / total_q2, 1)
        return build_question(
            topic="Data Interpretation",
            subtopic="Table Percentage Share",
            question=f"Units sold by department:\n{table_lines}\n\nWhat percentage of total Q2 units came from {depts[pick]}?",
            correct_answer=format_number(pct, decimals=1, suffix="%"),
            distractors=numeric_distractors(pct, rng, mistake_candidates=[pct + 5, max(1, pct - 5), round(q1_vals[pick] * 100.0 / sum(q1_vals), 1)], suffix="%", decimals=1, min_value=1, max_value=95),
            explanation=f"Q2 total = {total_q2}. {depts[pick]} share = {q2_vals[pick]}/{total_q2} × 100 ≈ {pct:.1f}%.",
            rng=rng,
            estimated_seconds=55,
        )
    if mode == "growth":
        t1, t2 = sum(q1_vals), sum(q2_vals)
        diff = t2 - t1
        pct = round(diff * 100.0 / t1, 1)
        return build_question(
            topic="Data Interpretation",
            subtopic="Aggregate Growth Rate",
            question=f"Units sold by department:\n{table_lines}\n\nWhat is the overall % change from Q1 total to Q2 total?",
            correct_answer=format_number(pct, decimals=1, suffix="%"),
            distractors=numeric_distractors(pct, rng, allow_negative=True, mistake_candidates=[pct + 4, pct - 4, round(diff * 100.0 / t2, 1)], suffix="%", decimals=1),
            explanation=f"Q1 total = {t1}, Q2 total = {t2}. % change = ({t2} − {t1})/{t1} × 100 ≈ {pct:.1f}%.",
            rng=rng,
            estimated_seconds=60,
        )
    i, j = sample_distinct([0, 1, 2, 3], 2, rng)
    a, b = q2_vals[i], q2_vals[j]
    g = math.gcd(a, b)
    return build_question(
        topic="Data Interpretation",
        subtopic="Table Ratio Comparison",
        question=f"Units sold by department:\n{table_lines}\n\nWhat is the simplified Q2 ratio of {depts[i]} to {depts[j]}?",
        correct_answer=f"{a//g}:{b//g}",
        distractors=ratio_distractors(a, b, rng),
        explanation=f"Q2 values are {a} and {b}. Dividing by GCD({a}, {b}) = {g} gives {a//g}:{b//g}.",
        rng=rng,
        estimated_seconds=45,
    )


def gen_medical_clinical_ratio(rng: random.Random) -> Dict:
    mode = rng.choice(["dosage", "iv_drip", "screening"])
    if mode == "dosage":
        weight = rng.choice([40, 50, 60, 70, 75, 80, 90])
        mg_per_kg = rng.choice([2, 4, 5, 8, 10, 12, 15])
        doses = rng.choice([1, 2, 3])
        ans = weight * mg_per_kg * doses
        freq = {1: "single dose", 2: "2 divided doses total/day", 3: "3 doses total/day"}[doses]
        return build_question(
            topic="Clinical Reasoning",
            subtopic="Dosage Calculation (UCAT)",
            question=f"A patient weighs {weight} kg and is prescribed {mg_per_kg} mg/kg per dose ({freq}).\nWhat is the total medication administered per day?",
            correct_answer=f"{ans} mg",
            distractors=numeric_distractors(ans, rng, mistake_candidates=[weight * mg_per_kg, ans + weight, max(10, ans - mg_per_kg * weight)], suffix=" mg", min_value=10),
            explanation=f"Per dose = {weight} × {mg_per_kg} = {weight*mg_per_kg} mg. Over {doses} dose(s) = {ans} mg.",
            rng=rng,
            estimated_seconds=40,
        )
    if mode == "iv_drip":
        volume = rng.choice([500, 600, 750, 900, 1000, 1200, 1500])
        hours = rng.choice([2, 3, 4, 5, 6, 8, 10])
        while volume % hours != 0:
            hours = rng.choice([2, 4, 5, 6, 10])
        rate = volume // hours
        return build_question(
            topic="Clinical Reasoning",
            subtopic="IV Infusion Rate (UCAT)",
            question=f"A clinician must infuse {volume} mL of saline evenly over {hours} hours.\nWhat pump rate (in mL/hr) should be set?",
            correct_answer=f"{rate} mL/hr",
            distractors=numeric_distractors(rate, rng, mistake_candidates=[rate + 25, max(10, rate - 25), volume // (hours + 1)], suffix=" mL/hr", min_value=10),
            explanation=f"Rate = Total Volume / Hours = {volume} / {hours} = {rate} mL/hr.",
            rng=rng,
            estimated_seconds=35,
        )
    total = rng.choice([200, 400, 500, 800, 1000])
    prevalence_pct = rng.choice([5, 10, 15, 20, 25])
    sensitivity_pct = rng.choice([80, 90, 95])
    diseased = total * prevalence_pct // 100
    true_pos = diseased * sensitivity_pct // 100
    return build_question(
        topic="Clinical Reasoning",
        subtopic="Diagnostic Sensitivity (UCAT)",
        question=f"Out of {total} patients screened, {prevalence_pct}% actually have a condition.\nA test with {sensitivity_pct}% sensitivity is used.\nHow many affected patients test POSITIVE?",
        correct_answer=str(true_pos),
        distractors=numeric_distractors(true_pos, rng, mistake_candidates=[diseased, total * sensitivity_pct // 100, true_pos + 10], min_value=1),
        explanation=f"Affected = {prevalence_pct}% of {total} = {diseased}. True positives = {sensitivity_pct}% of {diseased} = {true_pos}.",
        rng=rng,
        estimated_seconds=50,
    )


def gen_coded_blood_relations(rng: random.Random) -> Dict:
    from ..corpus import PEOPLE_FEMALE, PEOPLE_MALE

    m1, m2 = sample_distinct(PEOPLE_MALE, 2, rng)
    f1, f2 = sample_distinct(PEOPLE_FEMALE, 2, rng)
    c = rng.choice([n for n in PEOPLE if n not in (m1, m2, f1, f2)])
    # Match gender strictly to each operator (+ father, − mother, × brother, ÷ sister)
    rules = [
        (m1, f"{m1} + {m2} × {c}", "Father", ("Brother", "Uncle", "Grandfather"), f"{m1} is the father of {m2}, and {m2} is the brother of {c}, so {m1} is {c}'s father."),
        (f1, f"{f1} − {f2} ÷ {c}", "Mother", ("Aunt", "Sister", "Grandmother"), f"{f1} is the mother of {f2}, and {f2} is the sister of {c}, so {f1} is {c}'s mother."),
        (m1, f"{m1} × {m2} + {c}", "Paternal Uncle", ("Father", "Brother", "Cousin"), f"{m1} is the brother of {m2}, who is the father of {c} → paternal uncle."),
        (f1, f"{f1} ÷ {f2} − {c}", "Maternal Aunt", ("Mother", "Sister", "Niece"), f"{f1} is the sister of {f2}, who is the mother of {c} → maternal aunt."),
        (m1, f"{m1} + {m2} + {c}", "Paternal Grandfather", ("Father", "Uncle", "Brother"), f"{m1} is the father of {m2}, who is the father of {c} → paternal grandfather."),
        (f1, f"{f1} − {f2} − {c}", "Maternal Grandmother", ("Mother", "Aunt", "Sister"), f"{f1} is the mother of {f2}, who is the mother of {c} → maternal grandmother."),
        (m1, f"{m1} × {f1} − {c}", "Maternal Uncle", ("Father", "Paternal Uncle", "Cousin"), f"{m1} is the brother of {f1}, who is the mother of {c} → maternal uncle."),
        (f1, f"{f1} ÷ {m1} + {c}", "Paternal Aunt", ("Mother", "Maternal Aunt", "Sister"), f"{f1} is the sister of {m1}, who is the father of {c} → paternal aunt."),
    ]
    a, expr, ans, dists, exp = rng.choice(rules)
    legend = "X + Y: X is father of Y\nX − Y: X is mother of Y\nX × Y: X is brother of Y\nX ÷ Y: X is sister of Y"
    return build_question(
        topic="Blood Relations",
        subtopic="Coded Family Tree",
        question=f"Given the code:\n{legend}\n\nIn \"{expr}\", how is {a} related to {c}?",
        correct_answer=ans,
        distractors=list(dists),
        explanation=exp,
        rng=rng,
        estimated_seconds=50,
    )


def gen_circular_seating(rng: random.Random) -> Dict:
    names = sample_distinct(PEOPLE, 6, rng)
    # Clockwise around circle facing center: index+1 is to the LEFT, index-1 is to the RIGHT
    # Build unambiguous clues relative to seat 0 (names[0])
    s0, s1, s2, s3, s4, s5 = names
    clues = [
        f"{s0} sits directly opposite {s3}.",
        f"{s1} sits immediately to the right of {s0}.",
        f"{s5} sits immediately to the left of {s0}.",
        f"{s2} sits directly opposite {s5}.",
        f"{s4} sits between {s3} and {s5}.",
    ]
    ask = rng.choice([
        (f"Who sits directly opposite {s1}?", s4),
        (f"Who sits immediately to the right of {s3}?", s4),
        (f"Who sits immediately to the left of {s2}?", s3),
        (f"Who sits immediately between {s1} and {s3}?", s2),
    ])
    q_end, ans = ask
    return build_question(
        topic="Logical Deduction",
        subtopic="Circular Seating",
        question=(
            f"Six friends ({', '.join(sorted(names))}) sit around a circular table facing the center:\n"
            + "\n".join(f"• {cl}" for cl in clues)
            + f"\n\n{q_end}"
        ),
        correct_answer=ans,
        distractors=sample_distinct([n for n in names if n != ans], 3, rng),
        explanation=f"Clockwise order around the circle is {s0}, {s5}, {s4}, {s3}, {s2}, {s1}. Therefore the answer is {ans}.",
        rng=rng,
        estimated_seconds=65,
    )


GENERATORS: List[Callable[[random.Random], Dict]] = [
    gen_time_and_work,
    gen_successive_discount_or_profit,
    gen_si_ci_difference,
    gen_relative_speed,
    gen_mixture_alligation,
    gen_combinatorics,
    gen_probability,
    gen_linear_seating,
    gen_syllogism,
    gen_coded_operator,
    gen_assertion_reason,
    gen_data_interpretation_table,
    gen_medical_clinical_ratio,
    gen_coded_blood_relations,
    gen_circular_seating,
]
