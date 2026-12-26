# Bhajjoray Aptitude Curriculum Matrix (Kindergarten → IAS/IPS)

This document maps all **5 app difficulty tiers** to real-world cognitive frameworks, school boards, university entrance tests, medical aptitude exams, and civil services examinations. Every evergreen generator and daily `bhajjoray` Azure container LLM prompt follows this syllabus.

| App Level | Target Stage & Real-World Exams | Core Reasoning & Quantitative Question Types | Generators |
| :--- | :--- | :--- | :---: |
| **Kindergarten** | Pre-K / LKG / UKG · **CogAT Level 5–6** · **OLSAT Level A** (Ages 4–6) | Visual AB/AAB/ABB/ABC patterns, simple counting, exact specific-item counting, odd-one-out classification, group comparison (more/less), picture addition & takeaway subtraction, shape naming/sides/corners, visual associations, picture analogies, 2×2 visual matrices, positional following directions | **12** |
| **Easy** | **Class 1–5** · **IMO / NSO / Reasoning Olympiads** | Multi-rule emoji patterns, skip-counting series, 2-digit addition & subtraction word problems, equal-groups multiplication, 3×3 frequency grids, even/odd counting, polygon side sums, valid 12-hour clock math, analogies & odd-one-out, place value (IMO), money & equal sharing, alphabet patterns, calendar basics | **14** |
| **Medium** | **Class 6–10** · **NTSE MAT** · **JNVST** · **Sainik School** · Junior Olympiads | Multi-step shopping arithmetic, percentage/discount/markup, ratio sharing, speed-distance-time, mean & missing value, squares/geometric/alternating series, compass turns, Pythagoras shortest distance (NTSE), Caesar letter shift coding, alphanumeric series (`AZ, BY, CX`), age word problems, queue ranking, direct blood relations, HCF/LCM bell & ribbon problems, 2D/3D mensuration | **15** |
| **Hard** | **Class 11–12** · **Graduation / Campus Placements** · **Medical Entrance (UCAT QR & Decision Making, NEET Assertion-Reason)** · **SSC CGL / IBPS PO / CUET** | Time & work (combined/leaving), profit-loss & successive discounts, SI vs CI difference, relative speed (trains/boats), mixtures & alligation, permutations & combinations, probability without replacement & dice, linear seating, circular seating, two-premise syllogisms, coded operators, coded blood relations, **Assertion & Reason (NEET/CUET format)**, **Data Interpretation tables (UCAT/Placement)**, **Clinical dosage & IV drip ratios (UCAT/Medical)** | **15** |
| **Expert** | **IAS & IPS (UPSC CSE Prelims CSAT Paper II)** · **CAT / XAT** · **GATE Aptitude** · Senior Olympiad | Alternating-rate time & work, conditional probability & Bayes theorem, stars & bars combinatorics, second-order quadratic series, modular exponentiation & remainders, **Data Sufficiency (UPSC CSAT)**, 3-set Venn diagrams (inclusion-exclusion), clock hand angles & exact Gregorian day-of-week, iterative mixture dilution, multi-constraint ranking puzzles, **painted cube cuts (CSAT classic)**, **unit digit / trailing zeros / LCM remainder (CSAT Number System)**, **critical reasoning & administrative deduction (CSAT/UCAT)**, **DI caselets (CSAT)**, **circular track races** | **15** |

**Total curated evergreen generators:** **69** (plus fresh daily Python generators synthesized by the `bhajjoray` Azure container LLM).

---

## Notes on Exam Fidelity

- **Kindergarten (CogAT/OLSAT)**: Emphasizes visual, spatial, and positional logic requiring minimal reading.
- **School Classes 1–10 (IMO/NTSE MAT)**: Builds progressively from place value, calendar, and equal sharing up to Pythagoras direction sense, blood relations, alphanumeric series, HCF/LCM, and mensuration.
- **Medical Entrances**:
  - **NEET** tests Physics/Chemistry/Biology heavily via **Assertion (A) & Reason (R)** and statement-evaluation MCQs — represented by our `Assertion & Reason` generator.
  - **UCAT** tests **Quantitative Reasoning** (tables, rates, percentages, dosages) and **Decision Making** (syllogisms, deductions, logic puzzles) — represented in both `Hard` and `Expert`.
- **IAS / IPS (UPSC CSE Prelims CSAT Paper II)**: Directly covers Basic Numeracy (Class X level), Data Interpretation & Data Sufficiency, Number System (unit digits, trailing zeros, remainders), Painted Cubes, Circular Tracks, Venn Diagrams, Clocks/Calendars, Syllogisms, and Critical Reasoning.
