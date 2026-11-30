# P-06: hand-worked rounding cases for `calc/` (fill in by hand)

**Status:** done (29 November 2026). Answers worked by hand by Sanjay Singh; all 7 agree with the
calculator (`tests/calc/test_adjudication.py::test_p06_*`). **Task:** P-06 / CI-H1.
**Follow-up (30 November 2026):** the owner decided that the policy wording governs the
proportional cut, not the prospectus (ADR-0006 addendum). Case 8 at the end waits for the owner.

## Why

No test pins how `calc/` rounds money. If someone changes `to_rupees`
(`src/claimsense/calc/adjudication.py`), for example to banker's rounding, CI still passes. The
project rule for `calc/` is that a person works out the expected answers by hand first, and only
then is the code tested against them. Claude chose the inputs below. Claude did **not** write the
answers.

## The rule to apply

- The calculator keeps money in paise: 2 decimal places.
- A half paisa rounds **up** (commercial "half-up"): 0.005 becomes 0.01.
- Policy defaults (`PolicyRules`): room rent 2 % of the sum insured, at most Rs 5,000 a day; ICU
  5 %, at most Rs 10,000 a day; co-pay 5 %.
- When the room (or ICU) costs more a day than the limit, each linked line (doctor fees, OT,
  investigations, procedure) is cut by the same proportion: deduction = amount × (1 − limit ÷
  actual daily rate).

## Cases

Write each answer in rupees and paise (for example `123.45`). Add a line of working if you want.

| # | What | Input | Your answer (Rs) | Working |
|---|---|---|---|---|
| 1 | Round to paise | 10.005 | 10.01 | Third decimal is exactly 5 → half-up rounds up |
| 2 | Round to paise | 10.025 (half-up and banker's rounding differ here) | 10.03 | Half-up → 10.03 (banker's would give 10.02, rounding to the even 2) |
| 3 | Round to paise | 10.0049 | 10.00 | 0.0049 is below half a paisa → rounds down |
| 4 | Co-pay 5 % | on Rs 1,234.50 | 61.73 | 1,234.50 × 0.05 = 61.725 → 61.73 (payable after co-pay: 1,172.77) |
| 5 | Co-pay 5 % | on Rs 1,234.30 | 61.72 | 1,234.30 × 0.05 = 61.715 → 61.72 (payable after co-pay: 1,172.58) |
| 6 | Room limit and cut | sum insured Rs 2,50,000; single room Rs 6,000 a day; doctor fees Rs 12,345. What is the doctor-fee deduction? | 2,057.50 | Limit = min(2% × 2,50,000 = 5,000; cap 5,000) = 5,000. Deduction = 12,345 × (1 − 5,000/6,000) = 12,345 ÷ 6 = 2,057.50 (doctor fee payable: 10,287.50) |
| 7 | ICU limit and cut | sum insured Rs 1,50,000; ICU Rs 9,000 a day; OT charges Rs 10,001. What is the OT deduction? | 1,666.83 | Limit = min(5% × 1,50,000 = 7,500; cap 10,000) = 7,500. Deduction = 10,001 × (1 − 7,500/9,000) = 10,001 ÷ 6 = 1,666.833… → 1,666.83 (OT payable: 8,334.17) |

## What happens next

Give the filled-in table to Claude, or write the numbers into `tests/calc/test_adjudication.py`
yourself. Each case becomes one test that compares the calculator with your number. Where your
number and the calculator disagree, stop: either the rule or the code is wrong, and that is a
decision for you.

## Decided: which lines get the proportional cut (30 November 2026)

The policy wording and the prospectus say different things:

- **Policy wording, Note 4.1(b), p. 8:** "all other expenses incurred at the Hospital, with the
  exception of cost of medicines" are cut in proportion. Only medicines are exempt.
- **Prospectus, p. 8, Note b:** the cut does not apply to (1) pharmacy and consumables, (2) implants
  and medical devices, (3) diagnostics. It is also not applied at hospitals that do not bill
  differently by room category (as shown by the hospital's tariff).

**Decision of the owner:** the policy wording governs (ADR-0006 addendum). Diagnostics
(`investigations`) stay in the cut, and the calculator needs no input for differential billing.

One gap to the wording remains: both calculators leave `consumables` lines uncut. No amount changes
today, because every consumables line in the dev and red-team claims is non-payable and deducted in
full. The owner decided that a consumables line ruled payable is cut like every other expense.
Case 8 pins that rule. Today the calculator deducts nothing from this line, so the test fails
first, and then the calculators change.

## Case 8 (fill in by hand)

Apply the rule above: when the room costs more a day than the limit, every line except medicines
is cut by the same proportion, a payable consumables line included.

| # | What | Input | Your answer (Rs) | Working |
|---|---|---|---|---|
| 8 | Room limit and cut on a payable consumable | sum insured Rs 2,00,000; single room Rs 6,000 a day for 1 day; consumables Rs 1,234, ruled payable (not on the non-payable list). What is the consumables deduction? | | |
