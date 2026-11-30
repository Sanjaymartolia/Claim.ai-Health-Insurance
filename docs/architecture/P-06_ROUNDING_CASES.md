# P-06: hand-worked rounding cases for `calc/`

**Status:** done (29 November 2026). Answers worked by hand by Sanjay Singh; all 7 agree with the
calculator (`tests/calc/test_adjudication.py::test_p06_*`). **Task:** P-06 / CI-H1.
**Follow-up (30 November 2026):** the owner decided that the policy wording governs the
proportional cut, not the prospectus (ADR-0006 addendum). The owner answered case 8 (Rs 411.33),
and both calculators now cut a payable consumables line.

## Why

Until 29 November 2026 no test pinned how `calc/` rounds money: a change of `to_rupees`
(`src/claimsense/calc/adjudication.py`) to banker's rounding would have passed CI. The project
rule for `calc/` is that a person works out the expected answers by hand first, and only then is
the code tested against them. Claude chose the inputs below. Claude did **not** write the
answers. Cases 1 to 7 now pin the rule: banker's rounding fails cases 1, 2 and 4.

## The rule to apply

- The calculator keeps money in paise: 2 decimal places.
- A half paisa rounds **up** (commercial "half-up"): 0.005 becomes 0.01.
- Policy defaults (`PolicyRules`): room rent 2 % of the sum insured, at most Rs 5,000 a day; ICU
  5 %, at most Rs 10,000 a day; co-pay 5 %.
- When the room (or ICU) costs more a day than the limit, each linked line (doctor fees, OT,
  investigations, procedure and other) is cut by the same proportion: deduction = amount × (1 −
  limit ÷ actual daily rate). Medicines are never cut (clause 4.1.1, Note b; ADR-0006).

## Cases

Write each answer in rupees and paise (for example `123.45`). Add a line of working if you want.

| # | What | Input | Your answer (Rs) | Working |
|---|---|---|---|---|
| 1 | Round to paise | 10.005 (half-up and banker's rounding differ here too) | 10.01 | Third decimal is exactly 5 → half-up rounds up |
| 2 | Round to paise | 10.025 (half-up and banker's rounding differ here) | 10.03 | Half-up → 10.03 (banker's would give 10.02, rounding to the even 2) |
| 3 | Round to paise | 10.0049 | 10.00 | 0.0049 is below half a paisa → rounds down |
| 4 | Co-pay 5 % | on Rs 1,234.50 | 61.73 | 1,234.50 × 0.05 = 61.725 → 61.73 (payable after co-pay: 1,172.77) |
| 5 | Co-pay 5 % | on Rs 1,234.30 | 61.72 | 1,234.30 × 0.05 = 61.715 → 61.72 (payable after co-pay: 1,172.58) |
| 6 | Room limit and cut | sum insured Rs 2,50,000; single room Rs 6,000 a day; doctor fees Rs 12,345. What is the doctor-fee deduction? | 2,057.50 | Limit = min(2% × 2,50,000 = 5,000; cap 5,000) = 5,000. Deduction = 12,345 × (1 − 5,000/6,000) = 12,345 ÷ 6 = 2,057.50 (doctor fee payable: 10,287.50) |
| 7 | ICU limit and cut | sum insured Rs 1,50,000; ICU Rs 9,000 a day; OT charges Rs 10,001. What is the OT deduction? | 1,666.83 | Limit = min(5% × 1,50,000 = 7,500; cap 10,000) = 7,500. Deduction = 10,001 × (1 − 7,500/9,000) = 10,001 ÷ 6 = 1,666.833… → 1,666.83 (OT payable: 8,334.17) |

## Where the cases are tested

Cases 1 to 7 are tests in `tests/calc/test_adjudication.py` (`test_p06_*`), and all 7 agree with
the calculator. Case 8 is one test for each calculator:
`tests/calc/test_adjudication.py::test_p06_room_breach_cuts_a_payable_consumable` and
`tests/orchestration/test_reference_calculator.py::test_a_payable_consumable_is_cut_like_other_expenses`.
Where an answer and the calculator disagree, stop: either the rule or the code is wrong, and that
is a decision for the owner.

## Decided: which lines get the proportional cut (30 November 2026)

The policy wording and the prospectus say different things:

- **Policy wording, clause 4.1.1, Note b, p. 8 (ADR-0006):** "all other expenses incurred at the Hospital, with the
  exception of cost of medicines" are cut in proportion. Only medicines are exempt.
- **Prospectus, p. 8, Note b:** the cut does not apply to (1) pharmacy and consumables, (2) implants
  and medical devices, (3) diagnostics. It is also not applied at hospitals that do not bill
  differently by room category (as shown by the hospital's tariff).

**Decision of the owner:** the policy wording governs (ADR-0006 addendum). Diagnostics
(`investigations`) stay in the cut, and the calculator needs no input for differential billing.

One gap to the wording remained: both calculators left `consumables` lines uncut. No amount in the
dev and red-team claims depends on it, because every consumables line there is non-payable and
deducted in full. The owner decided that a consumables line ruled payable is cut like every other expense.
Case 8 pins that rule. Before the change the calculators deducted nothing from this line, so both
tests failed first (30 November 2026). Then `consumables` joined the linked categories in both
calculators (`LINKED_CATEGORIES` in `calc/adjudication.py`, `LINKED` in `agents/services.py`).

## Case 8

Apply the rule above: when the room costs more a day than the limit, every line except medicines
is cut by the same proportion, a payable consumables line included.

| # | What | Input | Your answer (Rs) | Working |
|---|---|---|---|---|
| 8 | Room limit and cut on a payable consumable | sum insured Rs 2,00,000; single room Rs 6,000 a day for 1 day; consumables Rs 1,234, ruled payable (not on the non-payable list). What is the consumables deduction? | 411.33 | |
