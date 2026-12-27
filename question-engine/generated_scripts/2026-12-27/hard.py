import random
import math
import fractions
import decimal
import itertools
from engine import corpus

def gen_time_work_partial_leave(rng: random.Random):
    # Scenario: Two workers with partial start/leave
    workers = corpus.sample_distinct(corpus.PEOPLE, 2, rng)
    city = rng.choice(corpus.CITIES)
    work = rng.choice([
        f"painting a mural at the {city} station",
        f"assembling desks for {city} Public Library",
        f"setting up lights for an event at {city} Hall",
        f"cleaning the auditorium of {city} College",
        f"decorating the main hall in {city}",
    ])
    a_time = rng.randint(8, 15)
    b_time = rng.randint(a_time+2, a_time+8)
    total_work = 1  # Assume 1 unit of work
    leave_time = rng.randint(2, 5)
    # Ensure leave_time < total_time
    while leave_time >= (a_time*b_time)//math.gcd(a_time,b_time):
        leave_time = rng.randint(2, 5)
    # Calculate rates
    a_rate = 1/a_time
    b_rate = 1/b_time
    # Both start together, B leaves after leave_time days
    # Work done in leave_time days by both = leave_time*(a_rate+b_rate)
    work_done_together = leave_time*(a_rate+b_rate)
    remaining_work = total_work - work_done_together
    # A completes remaining work alone
    time_a_alone = remaining_work / a_rate
    total_days = leave_time + time_a_alone
    correct = corpus.format_number(total_days, decimals=2, suffix=" days")
    distractors = corpus.numeric_distractors(
        correct=float(f"{total_days:.2f}"),
        rng=rng,
        mistake_candidates=[
            leave_time + (remaining_work/(a_rate+b_rate)),  # Wrongly both finish all
            (total_work/(a_rate+b_rate)),  # both together only
            leave_time + (remaining_work/b_rate),  # B finishes remaining
            leave_time + (remaining_work/(a_rate*1.1)),  # A is 10% faster
        ],
        decimals=2,
        prefix="",
        suffix=" days",
    )
    explanation = (
        f"{workers[0]} and {workers[1]} work rates: 1/{a_time} and 1/{b_time} per day.\n"
        f"Both work {leave_time} days: work = {leave_time}×(1/{a_time}+1/{b_time}) = {work_done_together:.2f}.\n"
        f"Remaining work: {remaining_work:.2f}. {workers[0]} alone: {remaining_work:.2f}/(1/{a_time}) = {time_a_alone:.2f} days.\n"
        f"Total time: {leave_time} + {time_a_alone:.2f} = {total_days:.2f} days."
    )
    return corpus.build_question(
        topic="Time & Work",
        subtopic="Partial Start/Leave",
        question=(
            f"{workers[0]} and {workers[1]} are {rng.choice(corpus.PROFESSIONS)} tasked with {work}. "
            f"They start together, but after {leave_time} days, {workers[1]} leaves. "
            f"{workers[0]} alone completes the rest in {corpus.format_number(time_a_alone, decimals=2)} days. "
            f"If {workers[0]} alone can finish in {a_time} days and {workers[1]} in {b_time} days, "
            f"how many days did the whole job take?"
        ),
        correct_answer=correct,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(60, 85),
    )

def gen_successive_discounts_profit(rng: random.Random):
    # Scenario: Marked price, successive discounts, then profit calculation
    item_price_tuple = rng.choice(corpus.ITEMS_WITH_PRICES)
    if isinstance(item_price_tuple, (list, tuple)) and len(item_price_tuple) >= 2:
        item = str(item_price_tuple[0])
        price = float(item_price_tuple[1])
    else:
        item = str(item_price_tuple)
        price = rng.randint(100, 1000)
    shop = rng.choice(corpus.COMPANIES)
    marked_price = rng.randint(int(price*1.3), int(price*1.7))
    d1 = rng.randint(10, 25)
    d2 = rng.randint(5, 20)
    cost_price = rng.randint(int(marked_price*0.6), int(marked_price*0.85))
    # Successive discounts
    sp1 = marked_price * (1 - d1/100)
    sp_final = sp1 * (1 - d2/100)
    profit = sp_final - cost_price
    currency = corpus.CURRENCIES[rng.randint(0, len(corpus.CURRENCIES)-1)]
    correct = corpus.format_number(profit, decimals=2, prefix=currency+" ")
    # Distractors: common mistakes
    distractors = corpus.numeric_distractors(
        correct=profit,
        rng=rng,
        mistake_candidates=[
            marked_price * (1 - (d1+d2)/100) - cost_price,  # Simple sum discount
            sp_final - marked_price,  # Profit using marked price
            sp1 - cost_price,  # Only first discount
            sp_final - (cost_price*1.05),  # Cost price 5% higher
        ],
        decimals=2,
        prefix=currency+" ",
    )
    explanation = (
        f"Marked price: {marked_price}. First discount: {d1}% → {sp1:.2f}. "
        f"Second discount: {d2}% → {sp_final:.2f}. "
        f"Profit = {sp_final:.2f} - Cost price ({cost_price}) = {profit:.2f}."
    )
    return corpus.build_question(
        topic="Commercial Math",
        subtopic="Successive Discounts & Profit",
        question=(
            f"A {item} at {shop} has marked price {corpus.format_number(marked_price)}. "
            f"The shop offers {d1}% off, then an extra {d2}% off on the reduced price. "
            f"If the cost price is {corpus.format_number(cost_price)}, what is the profit?"
        ),
        correct_answer=correct,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(45, 70),
    )

def gen_si_ci_comparison_two_years(rng: random.Random):
    # SI/CI comparison for 2 years
    person = rng.choice(corpus.PEOPLE)
    principal = rng.randint(2000, 6000)
    rate = rng.randint(6, 14)
    # SI: P*R*T/100
    si = principal * rate * 2 / 100
    # CI: P*(1+R/100)^2 - P
    ci = principal * ((1 + rate/100)**2 - 1)
    diff = ci - si
    currency = corpus.CURRENCIES[rng.randint(0, len(corpus.CURRENCIES)-1)]
    correct = corpus.format_number(diff, decimals=2, prefix=currency)
    # Distractors: common mistakes
    wrong_diff = principal * rate**2 / 10000  # Only interest-on-interest
    distractors = corpus.numeric_distractors(
        correct=diff,
        rng=rng,
        mistake_candidates=[
            ci,  # CI only
            si,  # SI only
            wrong_diff,  # interest-on-interest
            diff*1.5,  # 50% more
        ],
        decimals=2,
        prefix=currency,
    )
    explanation = (
        f"SI for 2 years: {principal}×{rate}×2/100 = {si:.2f}.\n"
        f"CI: {principal}×((1+{rate}/100)^2-1) = {ci:.2f}.\n"
        f"Difference: {ci:.2f} - {si:.2f} = {diff:.2f}."
    )
    return corpus.build_question(
        topic="Finance",
        subtopic="SI vs CI",
        question=(
            f"{person} invests {corpus.format_number(principal)} at {rate}% per annum. "
            f"What is the difference between compound and simple interest after 2 years?"
        ),
        correct_answer=correct,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(55, 75),
    )

def gen_mixture_alligation_ratio(rng: random.Random):
    # Alligation: Blend two concentrations to get required mean concentration
    chem1 = rng.choice(["sugar", "salt", "alcohol", "acid"])
    vessel1 = rng.choice(corpus.VENUES)
    vessel2 = rng.choice([v for v in corpus.VENUES if v != vessel1])
    perc_high = rng.randint(40, 75)
    perc_low = rng.randint(10, perc_high-15)
    req_perc = rng.randint(perc_low+3, perc_high-3)
    # Ensure perc_high > req_perc > perc_low
    # Alligation formula: ratio = (perc_high - req_perc) : (req_perc - perc_low)
    x = perc_high - req_perc
    y = req_perc - perc_low
    # The ratio tells us mix parts of 'lower%' solution (y) to 'higher%' solution (x)
    # The final mixture will be: mix 'lower%' solution : 'higher%' solution = y : x
    # But commonly, answer is given as 'higher' : 'lower', so reverse y:x to x:y
    correct_ratio = fractions.Fraction(x, y).limit_denominator()
    correct = f"{correct_ratio.numerator}:{correct_ratio.denominator}"
    # Distractors: reversed, swapped, summed, simple difference
    distractors = []
    # Reversed ratio
    rev_ratio = fractions.Fraction(y, x).limit_denominator()
    if f"{rev_ratio.numerator}:{rev_ratio.denominator}" != correct:
        distractors.append(f"{rev_ratio.numerator}:{rev_ratio.denominator}")
    # Sum
    sum_ratio = x+y
    if sum_ratio > 0 and f"{sum_ratio}:{sum_ratio}" != correct and f"{sum_ratio}:{sum_ratio}" != f"{rev_ratio.numerator}:{rev_ratio.denominator}":
        distractors.append(f"{sum_ratio}:{sum_ratio}")
    # Simple difference
    if x != y and f"{abs(x-y)}:{abs(x-y)}" != correct and f"{abs(x-y)}:{abs(x-y)}" != f"{rev_ratio.numerator}:{rev_ratio.denominator}":
        distractors.append(f"{abs(x-y)}:{abs(x-y)}")
    # Add a random plausible ratio
    alt_x = x+1 if x+1 != y else x+2
    alt_y = y+1 if y+1 != x else y+2
    alt_ratio = fractions.Fraction(alt_x, alt_y).limit_denominator()
    alt_ratio_str = f"{alt_ratio.numerator}:{alt_ratio.denominator}"
    if alt_ratio_str != correct and alt_ratio_str not in distractors:
        distractors.append(alt_ratio_str)
    # Ensure 4 distinct distractors
    while len(distractors) < 4:
        extra = f"{rng.randint(1, 9)}:{rng.randint(1, 9)}"
        if extra != correct and extra not in distractors:
            distractors.append(extra)
    distractors = distractors[:4]
    # Explanation with explicit mapping
    explanation = (
        f"Let solution A ({vessel1}) have {perc_high}% {chem1}, solution B ({vessel2}) {perc_low}% {chem1}.\n"
        f"Required: {req_perc}% {chem1}.\n"
        f"Alligation rule: Mix A:B = (perc_high-req):(req-perc_low) = ({perc_high}-{req_perc}):({req_perc}-{perc_low}) "
        f"= {x}:{y}.\n"
        f"Thus, mix {x} parts of '{perc_high}%' solution ({vessel1}) with {y} parts of '{perc_low}%' solution ({vessel2}) — ratio {correct_ratio.numerator}:{correct_ratio.denominator}."
    )
    return corpus.build_question(
        topic="Mixtures",
        subtopic="Alligation & Ratio",
        question=(
            f"{vessel1} contains a solution with {perc_high}% {chem1}, and {vessel2} contains one with {perc_low}% {chem1}. "
            f"To obtain a mixture with {req_perc}% {chem1}, in what ratio should you mix the {perc_high}% solution ({vessel1}) "
            f"with the {perc_low}% solution ({vessel2})? (Give ratio as {perc_high}%:{perc_low}%)"
        ),
        correct_answer=correct,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(40, 65),
    )

def gen_combinatorics_committee_arrangement(rng: random.Random):
    # Committee selection and podium arrangement (nCr, nPr)
    dept = rng.choice(corpus.DEPARTMENTS)
    people = corpus.sample_distinct(corpus.PEOPLE, 7, rng)
    n = 7
    r_committee = rng.randint(3, 5)
    r_podium = 3
    # nCr for committee, nPr for podium
    committee_ways = math.comb(n, r_committee)
    podium_ways = math.perm(n, r_podium)
    # Compound: select a committee, then arrange podium among committee
    compound_ways = committee_ways * math.perm(r_committee, r_podium)
    correct = corpus.format_number(compound_ways)
    # Distractors: nPr only, nCr only, nCr * nCr, nPr * nPr
    distractors = corpus.numeric_distractors(
        correct=compound_ways,
        rng=rng,
        mistake_candidates=[
            podium_ways,
            committee_ways,
            committee_ways * committee_ways,
            podium_ways * podium_ways,
        ],
        decimals=0,
    )
    explanation = (
        f"Committee: C({n},{r_committee}) = {committee_ways}. "
        f"Podium: Arrange {r_podium} from committee: P({r_committee},{r_podium}) = {math.perm(r_committee, r_podium)}.\n"
        f"Total: {committee_ways} × {math.perm(r_committee, r_podium)} = {compound_ways}."
    )
    return corpus.build_question(
        topic="Combinatorics",
        subtopic="Committee & Podium Arrangement",
        question=(
            f"In {dept}, {', '.join(people)} are eligible. "
            f"How many ways can you select a committee of {r_committee} members and then assign {r_podium} distinct awards among them?"
        ),
        correct_answer=correct,
        distractors=distractors,
        explanation=explanation,
        rng=rng,
        estimated_seconds=rng.randint(35, 55),
    )

GENERATORS = [
    gen_time_work_partial_leave,
    gen_successive_discounts_profit,
    gen_si_ci_comparison_two_years,
    gen_mixture_alligation_ratio,
    gen_combinatorics_committee_arrangement,
]
