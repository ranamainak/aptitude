import math
import random
from fractions import Fraction
from decimal import Decimal
import itertools
import datetime
import string
import collections
import statistics
import engine.corpus

# 1. Alternating Work: Workers operate on alternating days
def gen_alternating_work(rng: random.Random):
    PEOPLE = engine.corpus.PEOPLE
    ITEMS = engine.corpus.ITEMS_WITH_PRICES
    sample_distinct = engine.corpus.sample_distinct
    format_number = engine.corpus.format_number

    worker1, worker2 = sample_distinct(PEOPLE, 2, rng)
    item = rng.choice(ITEMS)[0]

    x = rng.randint(6, 12)
    y = rng.randint(8, 16)
    total_work = Fraction(1)
    rateA = Fraction(1, x)
    rateB = Fraction(1, y)

    # Step-by-step simulation
    work_done = Fraction(0)
    day = 0
    steps = []
    while work_done < total_work:
        day += 1
        if day % 2 == 1:
            work_done += rateA
            steps.append(f"Day {day}: {worker1} works, work done = {float(work_done):.6f}")
        else:
            work_done += rateB
            steps.append(f"Day {day}: {worker2} works, work done = {float(work_done):.6f}")
        if work_done >= total_work:
            break

    completed_on = day

    # Distractors: plausible mistakes from rates or swapped order
    mistake_candidates = [
        completed_on - 1,
        completed_on + 1,
        math.ceil(x * y / (x + y)),  # if they worked together
        x,  # time if only A worked
    ]
    options = engine.corpus.numeric_distractors(
        completed_on, rng, mistake_candidates=mistake_candidates, min_value=1, max_value=30
    )

    explanation = (
        f"{worker1} completes the {item} in {x} days (rate = 1/{x}), {worker2} in {y} days (rate = 1/{y}).\n"
        f"They work on alternate days, starting with {worker1}.\n"
        f"Step-by-step:\n" +
        "\n".join(steps[:7]) + (
            "\n... (continue until work done ≥ 1)" if len(steps) > 7 else ""
        ) +
        f"\nOn day {completed_on}, total work reaches or exceeds 1.\n"
        f"Thus, the assembly is completed in {completed_on} days."
    )

    return engine.corpus.build_question(
        topic="Time & Work",
        subtopic="Alternating Rates",
        question=(
            f"{worker1} and {worker2} are hired to assemble a {item}. {worker1} alone can finish it in {x} days, "
            f"{worker2} alone in {y} days. They work on alternate days starting with {worker1}. "
            f"In how many days will the assembly be completed?"
        ),
        correct_answer=format_number(completed_on),
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(90, 130)
    )

# 2. Bayes Probability: Posterior with two-stage urn draws
def gen_bayes_urn(rng: random.Random):
    CITIES = engine.corpus.CITIES
    sample_distinct = engine.corpus.sample_distinct
    format_number = engine.corpus.format_number
    fraction_distractors = engine.corpus.fraction_distractors

    city = rng.choice(CITIES)
    urns = ["Red", "Blue"]
    urn1, urn2 = urns
    balls_urn1 = rng.randint(3, 7)
    balls_urn2 = rng.randint(3, 7)
    white_urn1 = rng.randint(1, balls_urn1 - 1)
    white_urn2 = rng.randint(1, balls_urn2 - 1)
    black_urn1 = balls_urn1 - white_urn1
    black_urn2 = balls_urn2 - white_urn2

    # Step 1: Choose urn uniformly at random
    # Step 2: Draw a ball; it's white. What is the probability it came from urn1?

    p_urn1 = Fraction(1, 2)
    p_white_given_urn1 = Fraction(white_urn1, balls_urn1)
    p_urn2 = Fraction(1, 2)
    p_white_given_urn2 = Fraction(white_urn2, balls_urn2)

    numerator = p_urn1 * p_white_given_urn1
    denominator = numerator + p_urn2 * p_white_given_urn2
    ans_frac = numerator / denominator
    ans_frac = ans_frac.limit_denominator()

    # For explanation: show explicit denominator calculation and simplification
    numerator_str = f"(1/2) × ({white_urn1}/{balls_urn1}) = {Fraction(white_urn1, 2 * balls_urn1)}"
    p_white_given_urn2_str = f"(1/2) × ({white_urn2}/{balls_urn2}) = {Fraction(white_urn2, 2 * balls_urn2)}"
    denominator_str = f"{Fraction(white_urn1, 2 * balls_urn1)} + {Fraction(white_urn2, 2 * balls_urn2)} = {Fraction(white_urn1 * balls_urn2 + white_urn2 * balls_urn1, 2 * balls_urn1 * balls_urn2)}"
    simplified = f"{ans_frac.numerator}/{ans_frac.denominator}"

    distractors = fraction_distractors(ans_frac.numerator, ans_frac.denominator, rng)

    explanation = (
        f"Urns in {city}: {urn1} ({white_urn1} white, {black_urn1} black), {urn2} ({white_urn2} white, {black_urn2} black).\n"
        f"An urn is chosen at random, then a ball drawn is white.\n"
        f"Bayes' theorem:\n"
        f"P({urn1}|white) = [P({urn1}) × P(white|{urn1})] / [P({urn1}) × P(white|{urn1}) + P({urn2}) × P(white|{urn2})]\n"
        f"Numerator: {numerator_str}\n"
        f"{urn2} term: {p_white_given_urn2_str}\n"
        f"Denominator: {denominator_str}\n"
        f"Simplifying: {Fraction(white_urn1, 2 * balls_urn1)} / [{Fraction(white_urn1, 2 * balls_urn1)} + {Fraction(white_urn2, 2 * balls_urn2)}]\n"
        f"Final answer: {simplified}."
    )

    return engine.corpus.build_question(
        topic="Probability",
        subtopic="Bayes Theorem",
        question=(
            f"In {city}, there are two urns: the {urn1} urn contains {white_urn1} white and {black_urn1} black balls; "
            f"the {urn2} urn contains {white_urn2} white and {black_urn2} black balls. An urn is chosen at random, "
            f"and a ball drawn is white. What is the exact probability (fraction) that it came from the {urn1} urn?"
        ),
        correct_answer=f"{ans_frac.numerator}/{ans_frac.denominator}",
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(70, 120)
    )

# 3. Combinatorics: Stars & Bars with lower bounds
def gen_stars_bars_distribution(rng: random.Random):
    DEPARTMENTS = engine.corpus.DEPARTMENTS
    ITEMS = engine.corpus.ITEMS_WITH_PRICES
    sample_distinct = engine.corpus.sample_distinct
    format_number = engine.corpus.format_number

    item = rng.choice(ITEMS)[0]
    k = rng.randint(3, 5)
    n = rng.randint(7, 13)
    min_each = rng.randint(1, 3)
    departments = sample_distinct(DEPARTMENTS, k, rng)

    # Distribute n identical items among k departments, each gets at least min_each
    remaining = n - k * min_each
    if remaining < 0:
        n = k * min_each + rng.randint(0, 5)
        remaining = n - k * min_each

    stars_bars_n = remaining + k - 1
    stars_bars_k = k - 1
    ways = math.comb(stars_bars_n, stars_bars_k)

    mistake_candidates = [
        math.comb(n + k - 1, k - 1),  # ignoring lower bounds
        math.comb(n, k),  # general distribution
        math.comb(remaining + k, k - 1),  # off-by-one error
        ways + 1,
    ]
    options = engine.corpus.numeric_distractors(
        ways, rng, mistake_candidates=mistake_candidates, min_value=1
    )

    explanation = (
        f"Distribute {n} {item}s among {k} departments ({', '.join(departments)}), at least {min_each} each.\n"
        f"Each department's minimum: subtract {k} × {min_each} = {k*min_each} from total, so remaining = {n} - {k*min_each} = {remaining}.\n"
        f"Now, distribute remaining items freely among departments: stars & bars formula is C({stars_bars_n},{stars_bars_k}).\n"
        f"Here, C({stars_bars_n},{stars_bars_k}) = {ways}.\n"
        f"For example, if n={n}, k={k}, min_each={min_each}, remaining={remaining}, then C({stars_bars_n},{stars_bars_k}) is used because "
        f"we are placing {remaining} stars and {stars_bars_k} bars (to split among departments)."
    )

    return engine.corpus.build_question(
        topic="Combinatorics",
        subtopic="Stars & Bars with Lower Bounds",
        question=(
            f"A manager wishes to distribute {n} {item}s among {k} departments ({', '.join(departments)}), "
            f"ensuring each department gets at least {min_each}. In how many ways can this be done?"
        ),
        correct_answer=format_number(ways),
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(70, 110)
    )

# 4. Second-Order Series: Quadratic sequence with constant 2nd difference
def gen_second_order_series(rng: random.Random):
    CITIES = engine.corpus.CITIES
    sample_distinct = engine.corpus.sample_distinct
    format_number = engine.corpus.format_number

    city = rng.choice(CITIES)
    a = rng.randint(2, 7)
    b = rng.randint(3, 12)
    c = rng.randint(-10, 10)
    n = rng.randint(6, 9)
    seq = [a*k*k + b*k + c for k in range(1, n+1)]
    second_diff = seq[2] - 2*seq[1] + seq[0]  # constant

    # Show calculation for nth term
    term_str = f"{a}×{n}² + {b}×{n} + {c} = {a*n*n} + {b*n} + {c} = {a*n*n + b*n + c}"
    first_three_str = f"{seq[0]}, {seq[1]}, {seq[2]}"
    second_diff_str = f"{seq[2]} - 2×{seq[1]} + {seq[0]} = {second_diff}"

    mistake_candidates = [
        seq[n-2],
        seq[n-3],
        seq[n-1] + second_diff,
        seq[n-1] - second_diff,
    ]
    options = engine.corpus.numeric_distractors(
        seq[n-1], rng, mistake_candidates=mistake_candidates
    )

    explanation = (
        f"In {city}, the sequence has constant second differences.\n"
        f"First 3 terms: {first_three_str}.\n"
        f"Second difference: {second_diff_str} (constant).\n"
        f"General term: a×k² + b×k + c, with a={a}, b={b}, c={c}.\n"
        f"To find the {n}th term: plug k={n}:\n"
        f"{term_str}.\n"
        f"Thus, the {n}th term is {seq[n-1]}."
    )

    return engine.corpus.build_question(
        topic="Number Series",
        subtopic="Second-Order Differences",
        question=(
            f"In {city}, a sequence has constant second differences. First three terms are {seq[0]}, {seq[1]}, and {seq[2]}. "
            f"What is the {n}th term of the sequence?"
        ),
        correct_answer=format_number(seq[n-1]),
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(65, 95)
    )

# 5. Modular Arithmetic: Remainders of large powers
def gen_modular_remainder(rng: random.Random):
    COMPANIES = engine.corpus.COMPANIES
    sample_distinct = engine.corpus.sample_distinct
    format_number = engine.corpus.format_number

    company = rng.choice(COMPANIES)
    base = rng.randint(2, 9)
    exponent = rng.randint(13, 25)
    modulus = rng.randint(7, 17)
    remainder = pow(base, exponent, modulus)

    # For explanation, show calculation steps
    # If exponent is large, show reduction via pattern or cyclicity if possible
    # Otherwise, show explicit pow calculation

    mistake_candidates = [
        pow(base, exponent - 1, modulus),
        pow(base + 1, exponent, modulus),
        (base * exponent) % modulus,
        (base ** 2) % modulus,
    ]
    options = engine.corpus.numeric_distractors(
        remainder, rng, mistake_candidates=mistake_candidates, min_value=0, max_value=modulus-1
    )

    # Try to find the cycle length for base mod modulus
    residues = []
    for e in range(1, modulus + 5):
        residues.append(pow(base, e, modulus))
    # Find cycle
    cycle = None
    for i in range(1, len(residues)):
        if residues[i:] == residues[:len(residues)-i]:
            cycle = i
            break

    cycle_str = ""
    if cycle:
        cycle_str = f"\nResidues repeat every {cycle} exponent(s). So, exponent {exponent} corresponds to exponent {exponent % cycle} in the cycle."

    explanation = (
        f"{company} calculates the remainder when {base}^{exponent} is divided by {modulus}.\n"
        f"Compute pow({base}, {exponent}, {modulus})."
        f"{cycle_str}\n"
        f"Final remainder: {remainder}."
    )

    return engine.corpus.build_question(
        topic="Number Theory",
        subtopic="Modular Arithmetic",
        question=(
            f"{company} computes the remainder when {base}^{exponent} is divided by {modulus}. "
            f"What is the remainder?"
        ),
        correct_answer=format_number(remainder),
        distractors=options,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(50, 80)
    )

GENERATORS = [
    gen_alternating_work,
    gen_bayes_urn,
    gen_stars_bars_distribution,
    gen_second_order_series,
    gen_modular_remainder,
]
