# Audit engine: find the mistake behind the mistake

Most tests only tell you that an answer is wrong. This one checks **which step** went wrong.

It sets a realistic billing task: a customer ends a yearly contract early, and you work out what they are owed. If the answer is wrong, the engine compares it with three known mistakes and names the one that fits.

## The task

Yearly contract $36,500. Used for 73 of 365 days. Signing credit $2,500.

1. Find the unused part of the contract: **$29,200.00**
2. Take off the 20% ending fee: **-$5,840.00**
3. Take back the signing credit, because the customer left before day 180: **-$2,500.00**
4. Add 15% VAT to what is left: **+$3,129.00**

Final payment: **$23,989.00**

## What it can diagnose

| Answer given | What the engine says | Code |
| --- | --- | --- |
| $23,989.00 | Correct | none |
| $26,864.00 | Forgot to take back the signing credit | `ERR_ML_01` |
| $24,564.00 | Took off the credit before working out the fee | `ERR_ML_02` |
| $25,240.00 | Worked out VAT on the full unused amount | `ERR_ML_03` |
| $22,100.50 | Wrong, but not one of the known mistakes | `ERR_UNCLASSIFIED` |

## Run it

You need Python 3.10 or newer.

```bash
git clone https://github.com/jayvion-Strata/audit-engine.git
cd audit-engine
pip install -r requirements.txt
streamlit run app.py
```

The app works without an AI key. If you set `GEMINI_API_KEY`, AI rewrites the wording of the task. AI never does the maths or marks the answer.

## Test it

```bash
pip install pytest
python -m pytest
```

## Limits

- It knows three common mistakes. Anything else is reported as "not classified".
- It names the mistake that fits the number. It can't see how the person got there, so confirm with one question.
- The contract, fee and tax rules are made up for practice. They are not tax or legal advice.
- It has not been tested with real learners or staff yet.
