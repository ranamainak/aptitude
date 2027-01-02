import random
import math
import itertools
import datetime
from fractions import Fraction
from engine.corpus import (
    PEOPLE, CITIES, VENUES, PROFESSIONS, COMPANIES, DEPARTMENTS, VEHICLES_TEXT,
    MONTHS, DAYS_OF_WEEK, ITEMS_WITH_PRICES, CURRENCIES, EMOJI_CATEGORIES, CATEGORY_DISPLAY_NAMES,
    SHAPE_FACTS, VISUAL_ASSOCIATIONS, VERBAL_ANALOGIES, ODD_ONE_OUT_GROUPS,
    sample_distinct, format_number, numeric_distractors, ratio_distractors,
    fraction_distractors, format_time_12h, time_12h_distractors,
    build_question
)

def gen_alternating_work_shifted_start(rng: random.Random):
    workers = sample_distinct(PROFESSIONS, 2, rng)
    cities = sample_distinct(CITIES, 2, rng)
    names = sample_distinct(PEOPLE, 2, rng)
    item = rng.choice(ITEMS_WITH_PRICES)[0]
    total = rng.randint(40, 90)
    rate1 = rng.randint(3, 7)
    rate2 = rng.randint(5, 10)
    while rate1 == rate2 or rate1 + rate2 > total:
        rate1 = rng.randint(3, 7)
        rate2 = rng.randint(5, 10)
    delay = rng.randint(2, 5)
    done_alone = rate1 * delay
    remaining = total - done_alone
    together_rate = rate1 + rate2
    extra_days = math.ceil(remaining / together_rate)
    total_days = delay + extra_days
    q = (
        f"In {cities[0]}, {names[0]} ({workers[0]}) starts assembling {item}. {names[1]} ({workers[1]}) "
        f"joins after {delay} days. {names[0]} can assemble {rate1} units/day; {names[1]} can assemble {rate2} units/day. "
        f"Together, they must assemble {total} units. On which day will the task be completed?"
    )
    correct_answer = total_days
    distractors = numeric_distractors(correct_answer, rng, mistake_candidates=[delay, extra_days, delay+extra_days-1, total//together_rate], min_value=1)
    explanation = (
        f"{names[0]} works alone for {delay} days: {rate1} x {delay} = {done_alone} units. "
        f"Units remaining: {total} - {done_alone} = {remaining}. "
        f"Both together: {rate1}+{rate2} = {together_rate} units/day. "
        f"Days needed: ceil({remaining}/{together_rate}) = {extra_days}. "
        f"Total days: {delay}+{extra_days} = {total_days}."
    )
    return build_question(
        topic="Time & Work / Alternating Rates",
        subtopic="Delayed Start",
        question=q,
        correct_answer=str(correct_answer),
        distractors=[str(d) for d in distractors],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(60, 110)
    )

def gen_bayes_prob_two_departments(rng: random.Random):
    # Context: Bayes probability with two departments and two tests (positive, negative).
    departments = sample_distinct(DEPARTMENTS, 2, rng)
    company = rng.choice(COMPANIES)
    total_people = rng.randint(30, 80)
    p = rng.randint(10, total_people - 10)
    pos_given_A = rng.randint(2, 7)
    pos_given_B = rng.randint(1, 4)
    a_den = rng.randint(7, 10)
    b_den = rng.randint(5, 8)
    # Compute: P(A | positive result)
    P_A = Fraction(p, total_people)
    P_B = 1 - P_A
    P_pos_given_A = Fraction(pos_given_A, a_den)
    P_pos_given_B = Fraction(pos_given_B, b_den)
    numerator = P_A * P_pos_given_A
    denominator = P_A * P_pos_given_A + P_B * P_pos_given_B
    answer_frac = numerator / denominator
    # Generate 4 distinct fraction distractors, all as reduced fractions
    distractors_set = set()
    # Distractor 1: P_A (prior)
    distractor1 = P_A
    # Distractor 2: P_pos_given_A
    distractor2 = P_pos_given_A
    # Distractor 3: use numerator/denominator without Bayes (i.e. P_pos_given_B/P_pos_given_A)
    distractor3 = P_pos_given_B
    # Distractor 4: wrong denominator (P_A*P_pos_given_A + P_B*P_pos_given_A)
    wrong_denominator = P_A * P_pos_given_A + P_B * P_pos_given_A
    if wrong_denominator > 0:
        distractor4 = numerator / wrong_denominator
    else:
        distractor4 = Fraction(1, 2)
    # Distractor 5: swap numerator and denominator
    distractor5 = denominator / numerator if numerator != 0 else Fraction(1, 1)
    # Distractor 6: random fraction close to answer
    for _ in range(20):
        n = answer_frac.numerator + rng.randint(-5, 5)
        d = answer_frac.denominator + rng.randint(-5, 5)
        if d > 0 and n > 0:
            distractors_set.add(Fraction(n, d))
    distractors_set.update([distractor1, distractor2, distractor3, distractor4, distractor5])
    distractors_set.discard(answer_frac)
    distractors_list = []
    for f in distractors_set:
        if f != answer_frac and f.numerator > 0 and f.denominator > 0:
            distractors_list.append(f)
        if len(distractors_list) == 4:
            break
    # If not enough, pad with fractions from fraction_distractors
    if len(distractors_list) < 4:
        fd = fraction_distractors(answer_frac.numerator, answer_frac.denominator, rng)
        for n, d in fd:
            f = Fraction(n, d)
            if f != answer_frac and f not in distractors_list and f.numerator > 0 and f.denominator > 0:
                distractors_list.append(f)
            if len(distractors_list) == 4:
                break
    distractors_list = distractors_list[:4]
    q = (
        f"In {company}, {total_people} employees are in {departments[0]} ({p}) and {departments[1]} ({total_people-p}). "
        f"A test for a skill gives positive result with probability {pos_given_A}/{a_den} if from {departments[0]}, "
        f"and {pos_given_B}/{b_den} if from {departments[1]}. If an employee tests positive, what is the probability "
        f"they are from {departments[0]}?"
    )
    correct_answer = f"{answer_frac.numerator}/{answer_frac.denominator}"
    distractors = [f"{f.numerator}/{f.denominator}" for f in distractors_list]
    explanation = (
        f"P({departments[0]})={p}/{total_people}, P({departments[1]})={total_people-p}/{total_people}. "
        f"P(pos|{departments[0]})={pos_given_A}/{a_den}, P(pos|{departments[1]})={pos_given_B}/{b_den}. "
        f"Bayes: P({departments[0]}|pos) = [P({departments[0]})*P(pos|{departments[0]})] / "
        f"[P({departments[0]})*P(pos|{departments[0]}) + P({departments[1]})*P(pos|{departments[1]})] = "
        f"{numerator}/{denominator} = {correct_answer}."
    )
    return build_question(
        topic="Probability / Conditional & Bayes",
        subtopic="Department Skill Test",
        question=q,
        correct_answer=correct_answer,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(70, 120)
    )

def gen_stars_bars_distribution_minimums(rng: random.Random):
    item = rng.choice(ITEMS_WITH_PRICES)[0]
    recipients = sample_distinct(PEOPLE, rng.randint(3, 5), rng)
    total_items = rng.randint(len(recipients)*3+2, len(recipients)*7+7)
    min_each = rng.randint(2, 4)
    n = total_items - min_each*len(recipients)
    k = len(recipients)
    if n < 0:
        n = 0
    ways = math.comb(n + k - 1, k - 1)
    q = (
        f"{item} is to be distributed among {k} people ({', '.join(recipients)}), with each getting at least {min_each}. "
        f"In how many ways can this be done?"
    )
    correct_answer = str(ways)
    distractors = numeric_distractors(ways, rng, mistake_candidates=[math.comb(total_items + k - 1, k - 1), math.comb(n + k, k - 1), math.comb(n + k - 2, k - 2)], min_value=1)
    explanation = (
        f"Each must get at least {min_each}, so {min_each*k} allocated, {total_items - min_each*k} left. "
        f"Distribute remaining among {k}: C({n}+{k}-1, {k}-1) = C({n+k-1}, {k-1}) = {ways} ways."
    )
    return build_question(
        topic="Combinatorics / Stars & Bars",
        subtopic="Distributions with Minimums",
        question=q,
        correct_answer=correct_answer,
        distractors=[str(d) for d in distractors],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(60, 100)
    )

def gen_second_order_series_missing_term(rng: random.Random):
    a = rng.randint(2, 6)
    b = rng.randint(-3, 6)
    c = rng.randint(1, 15)
    n = rng.randint(6, 8)
    seq = [a*x*x + b*x + c for x in range(1, n+1)]
    missing_idx = rng.randint(1, n-2)
    shown = seq[:]
    shown[missing_idx] = None
    q_seq = []
    for i, val in enumerate(shown):
        if val is None:
            q_seq.append("?")
        else:
            q_seq.append(str(val))
    q = (
        f"A sequence follows a pattern: {', '.join(q_seq)}. "
        f"Find the missing term (denoted by '?')."
    )
    correct_answer = str(seq[missing_idx])
    distractors = numeric_distractors(seq[missing_idx], rng, mistake_candidates=[seq[missing_idx-1], seq[missing_idx+1], seq[missing_idx]+a, seq[missing_idx]-a], min_value=1)
    explanation = (
        f"Pattern: nth term = {a}*n^2 + {b}*n + {c}. "
        f"Missing is term #{missing_idx+1}: {a}*({missing_idx+1})^2 + {b}*({missing_idx+1}) + {c} = {correct_answer}."
    )
    return build_question(
        topic="Number Series / Second-Order Differences",
        subtopic="Quadratic Sequence, Missing Term",
        question=q,
        correct_answer=correct_answer,
        distractors=[str(d) for d in distractors],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(50, 90)
    )

def gen_modular_arithmetic_lcm_remainder(rng: random.Random):
    moduli_pool = [rng.randint(3, 9), rng.randint(5, 15), rng.randint(7, 19), rng.randint(11, 21)]
    moduli = sample_distinct(moduli_pool, 3, rng)
    moduli = sorted(moduli)
    r = rng.randint(1, min(moduli)-1)
    lcm = moduli[0]
    for m in moduli[1:]:
        lcm = lcm * m // math.gcd(lcm, m)
    smallest = lcm + r
    q = (
        f"A number leaves the same remainder {r} when divided by {moduli[0]}, {moduli[1]}, and {moduli[2]}. "
        f"What is the smallest such number greater than {r}?"
    )
    correct_answer = str(smallest)
    distractors = numeric_distractors(smallest, rng, mistake_candidates=[lcm, r, lcm*r, lcm+moduli[0], lcm+moduli[1]], min_value=r+1)
    explanation = (
        f"All numbers of form N = k*LCM + r, LCM of {moduli}: {lcm}. "
        f"Smallest > {r} is {lcm}+{r} = {smallest}."
    )
    return build_question(
        topic="Number Theory / Modular Arithmetic",
        subtopic="LCM Common Remainder",
        question=q,
        correct_answer=correct_answer,
        distractors=[str(d) for d in distractors],
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(60, 100)
    )

GENERATORS = [
    gen_alternating_work_shifted_start,
    gen_bayes_prob_two_departments,
    gen_stars_bars_distribution_minimums,
    gen_second_order_series_missing_term,
    gen_modular_arithmetic_lcm_remainder
]
