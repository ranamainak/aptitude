"""Topic and subtopic taxonomy blueprints across KG -> Class 12 -> Graduation/Medical -> IAS/IPS."""

from __future__ import annotations

from typing import Dict, List, Tuple

# Each difficulty maps to a list of (topic, subtopic, design_hint)
TAXONOMY: Dict[str, List[Tuple[str, str, str]]] = {
    "kindergarten": [
        ("Visual Patterns", "AB & AAB Repeat", "CogAT/OLSAT emoji sequences with clear alternating repetition"),
        ("Visual Patterns", "2x2 Visual Matrix", "CogAT 2x2 grid matrix where row 2 follows the same doubling or swap rule as row 1"),
        ("Counting", "Count Objects", "Count 3 to 9 identical emojis cleanly"),
        ("Counting", "Count Specific Item", "Count ONE named emoji among distinct distractors from another category"),
        ("Comparison", "More or Less", "Compare two clear groups of emojis"),
        ("Early Math", "Picture Addition", "Add two tiny groups (sums <= 10)"),
        ("Early Math", "Picture Takeaway", "OLSAT picture subtraction: eat/give away items and count what remains"),
        ("Classification", "Odd One Out", "3 distinct items from one category + 1 from another category (4 unique options)"),
        ("Shapes", "Shape Recognition", "Identify sides/corners or match shape emoji to name"),
        ("Logic", "Visual Associations", "Pair everyday objects or animals with what goes with them"),
        ("Logic", "Picture Analogies", "CogAT visual analogies (A -> B as C -> ?)"),
        ("Directions", "Following Directions", "OLSAT positional row questions (1st/2nd/3rd from left or right)"),
    ],
    "easy": [
        ("Visual Patterns", "ABC & ABBC Patterns", "Multi-element repeating emoji patterns"),
        ("Number Series", "Skip Counting", "Missing number counting by 2s, 3s, 4s, 5s, 6s, or 10s"),
        ("Alphabet Series", "Letter Patterns", "Class 1-5 Olympiad letter pairs or skip-letter sequences"),
        ("Arithmetic", "Addition Word Problem", "Short relatable story with 2-digit addition"),
        ("Arithmetic", "Subtraction Word Problem", "Short relatable story with positive result"),
        ("Arithmetic", "Simple Multiplication", "Equal groups story (3..9 x 3..9)"),
        ("Numbers", "Place Value", "Class 2-5 IMO place value or largest/smallest 3-digit number"),
        ("Numbers", "Even & Odd Counting", "Count even or odd values in a small list"),
        ("Money & Sharing", "Money & Equal Sharing", "Simple coin/bill total, change, or exact equal division"),
        ("Visual Logic", "Frequency Grid", "3x3 grid asking which icon appears most or least"),
        ("Geometry", "Shape Sides", "Consistent polygon side counts from SHAPE_FACTS"),
        ("Time", "Clock Addition", "Valid 12-hour clock time forward/backward (1..12 only)"),
        ("Calendar", "Days & Months", "Days of week forward/backward or days in a given non-Feb month"),
        ("Verbal Logic", "Analogies & Odd One Out", "Simple A:B :: C:? analogies or category odd-one-out"),
    ],
    "medium": [
        ("Arithmetic", "Multi-Step Shopping", "Buy items, apply quantity and change/total"),
        ("Percentages", "Percent & Discount", "Compute clean percentage increase, decrease, or sale price"),
        ("Ratios", "Ratio Sharing", "Split a total in ratio a:b"),
        ("Motion", "Speed Distance Time", "Clean integer travel word problems"),
        ("Statistics", "Mean & Missing Value", "Find average or find the missing score given the mean"),
        ("Number Series", "Squares & Geometric", "Squares, geometric, growing-diff, or alternating rules"),
        ("Alphanumeric Series", "NTSE MAT Pairs", "Opposite letter pairs (AZ, BY, CX) or letter+number sequences"),
        ("Directions", "Compass & Turns", "Start facing a direction, turn left/right/180, find final direction"),
        ("Directions", "Pythagoras Shortest Distance", "NTSE MAT right-angle displacement using Pythagorean triples"),
        ("Coding", "Letter Shift Cipher", "Uniform Caesar shift encoding/decoding"),
        ("Blood Relations", "Family Tree Deduction", "NTSE unambiguous family relations (uncle, aunt, grandfather, cousin)"),
        ("Algebra", "Age Problems", "Two-person age relation past/future solving exact integer ages"),
        ("Number System", "HCF & LCM Applications", "Traffic lights/bells ringing together (LCM) or equal ribbon cuts (HCF)"),
        ("Mensuration", "Area, Perimeter & Volume", "Class 6-10 rectangle, triangle, and cube problems"),
        ("Ordering", "Ranking & Position", "Total in a queue from top/bottom or semantic odd-one-out"),
    ],
    "hard": [
        ("Time & Work", "Combined & Leaving", "Two workers with partial start/leave"),
        ("Commercial Math", "Profit, Loss & Discounts", "Marked price, successive discounts, cost/selling price"),
        ("Finance", "Simple vs Compound Interest", "SI/CI comparison for 2 years with clean rates"),
        ("Motion", "Relative Speed", "Trains crossing platforms or boats upstream/downstream"),
        ("Mixtures", "Alligation & Ratio", "Blend two concentrations using alligation"),
        ("Combinatorics", "Permutations & Combinations", "Committee selection (nCr), podium awards (nPr), and row arrangements"),
        ("Probability", "Coins, Dice & Balls", "Exact reduced fractions using fractions.Fraction"),
        ("Logical Deduction", "Linear Seating", "Deduce exact seat from unambiguous clues"),
        ("Logical Deduction", "Circular Seating", "6 friends facing center around a circular table"),
        ("Syllogisms", "Two-Premise Logic", "Programmatically verified categorical deduction (All/Some/No)"),
        ("Blood Relations", "Coded Family Expressions", "Campus placement coded symbols (+, -, x, /) family trees"),
        ("Verbal Reasoning", "Coded Operators", "Custom mathematical operator substitution"),
        ("Assertion & Reason", "NEET / CUET Logic Format", "Evaluate Assertion (A) and Reason (R) truth and causal link"),
        ("Data Interpretation", "Compact Table Analysis", "Placement / UCAT 4-row table computing % share, growth, or ratio"),
        ("Clinical Reasoning", "Medical Dosage & Rates", "UCAT/Medical mg/kg dosage, IV drip mL/hr, dilution, or test sensitivity"),
    ],
    "expert": [
        ("Time & Work", "Alternating Rates", "Workers operating on alternating days"),
        ("Probability", "Conditional & Bayes", "Two-stage urn draws or posterior probability as exact fraction"),
        ("Combinatorics", "Stars & Bars", "Distribution with lower bounds C(n+k-1, k-1)"),
        ("Number Series", "Second-Order Differences", "Quadratic sequences with constant second differences"),
        ("Number Theory", "Modular Arithmetic", "Remainders of large powers using pow(a, b, m)"),
        ("Number System", "CSAT Unit Digits & Zeros", "UPSC CSAT unit digit of a^b, trailing zeros in N!, or LCM common remainder"),
        ("Data Sufficiency", "UPSC CSAT Statement Logic", "Programmatically verified Statement I vs Statement II sufficiency"),
        ("Set Theory", "3-Set Venn Diagram", "Exact inclusion-exclusion counts for surveys"),
        ("Spatial Reasoning", "Painted Cube Cuts", "UPSC CSAT N x N x N painted cube cut into 1x1x1 cubes (0/1/2/3 faces)"),
        ("Clocks & Calendars", "Angles & Day of Week", "Exact clock hand angle or calendar day via datetime.date"),
        ("Quantitative Finance", "Iterative Dilution", "Multi-stage mixture replacement"),
        ("Motion", "Circular Track Races", "Meeting time same/opposite direction or returning together at start"),
        ("Data Interpretation", "UPSC CSAT Caselet", "Multi-segment budget/population caselet computing weighted % growth"),
        ("Critical Reasoning", "CSAT / UCAT Deduction", "Contrapositive, modus tollens, and administrative policy logic"),
        ("Logic Puzzles", "Multi-Constraint Ordering", "Unique valid permutation verified with itertools.permutations"),
    ],
}


def get_taxonomy_for(difficulty: str) -> List[Tuple[str, str, str]]:
    return list(TAXONOMY[difficulty])
