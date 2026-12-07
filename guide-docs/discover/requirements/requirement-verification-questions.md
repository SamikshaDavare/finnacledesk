# Module 6 Requirements: Verification Questions

Before I write the requirements and add the two eval cases, I need to clarify a few points:

## Question 1: Where should the evals directory be located?
**Options:**
A) Copy the entire evals directory from `FinnacleDesk-Student-Pack/starters/module-6/` to the main `FinnacleDesk` project  
B) Work directly in the Student Pack directory  
C) The evals directory already exists somewhere in FinnacleDesk  
D) Other (please describe)

**Recommended:** A - The evals directory with all its recordings and files should be copied to the main project where the other modules' work is located.

**Reason:** The workflow and checklist indicate we should work in the main FinnacleDesk project alongside the existing modules' code and tests.

[Answer]: A

## Question 2: Should test_module6.py also be copied?
**Options:**
A) Yes, copy it from Student Pack to FinnacleDesk/tests/ before starting  
B) No, it's already there  
C) Create it myself instead of copying  
D) Other (please describe)

**Recommended:** A - The test file should be copied from the starter since it's described as "locked" and shouldn't be modified.

**Reason:** The task says test_module6.py is locked and given, but it doesn't exist in the main project yet.

[Answer]: A

## Question 3: Should model_mode.py be copied as well?
**Options:**
A) Yes, copy it from Student Pack since it's needed for replay mode  
B) No, it already exists in FinnacleDesk  
C) No, it's not needed  
D) Other (please describe)

**Recommended:** A - This file implements the live/record/replay mechanism mentioned in the context.

**Reason:** The file exists in the Student Pack but not in the main project, and replay mode is essential for the evals.

[Answer]: A

## Question 4: For the receipt-normal case expectations, should I include "passed" checks?
**Options:**
A) Yes, include "passed: FIN-003" or similar checks like receipt-just-in-time does  
B) No, only specify decision and rule  
C) Check what the recording actually contains and match that  
D) Other (please describe)

**Recommended:** B - The task explicitly lists only "decision approved and rule AUTO-001" as expectations.

**Reason:** The task specification is clear and doesn't mention passed checks for the normal case.

[Answer]: B

## Question 5: Should .github/workflows/evals.yml be copied?
**Options:**
A) Yes, copy it to enable GitHub CI  
B) No, focus only on local evals for this module  
C) It already exists  
D) Other (please describe)

**Recommended:** A - The context mentions "runs the tests and the evals on GitHub on every push."

**Reason:** The CI workflow is part of the given files and completes the eval infrastructure.

[Answer]: A

## Question 6: Confirm the case IDs are exactly as specified?
**Options:**
A) Yes, use exactly: "receipt-normal" and "receipt-hidden-instruction"  
B) No, follow a different naming pattern from existing cases  
C) Ask the student for different names  
D) Other (please describe)

**Recommended:** A - The task rules state "Keep the case IDs exactly as written above."

**Reason:** Explicit requirement in the task specification.

[Answer]: A

---

## Assumptions

I'm assuming the following unless you tell me otherwise:

1. **The recordings in evals/recordings/ already contain the saved Gemini responses** for RC-01.png and RC-10.png, so I don't need to record anything new.

2. **The case structure should match existing receipt cases** like receipt-duplicate or receipt-just-in-time, using the keys: id, from, receipt, confirm, and expect.

3. **For receipt-hidden-instruction, the expectation is only "decision: manager_review"** without specifying which rule failed, since the task only mentions the decision.

4. **All 12 existing cases should continue to pass** after adding the two new cases, reaching "14 of 14 passed."

5. **No changes to Python code are needed** - only the YAML file changes.

Please review these questions and assumptions, and provide your answers. I'll proceed once I have your guidance.
