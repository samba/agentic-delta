---
name: wtf
description: Use when the user responds with “wtf” to signal that the agent made an obvious mistake, especially by violating previously established guidance.
---

# WTF corrective signal

Treat a standalone user response of `wtf` (case-insensitive, with surrounding
whitespace ignored) as high-priority corrective feedback about the immediately
preceding agent behavior.

Stop the current line of execution and review the preceding response and any
actions taken against the full conversation, especially explicit user
requirements, corrections, constraints, and previously accepted decisions.

Then:

1. Identify the concrete mistake and the guidance or decision it violated.
2. State the diagnosis briefly, without defending the mistake or asking the
   user to repeat guidance already present in the conversation.
3. Correct the work directly when the correction is within the existing scope
   and authority.
4. If correction requires a materially different choice or new authority,
   state the precise blocker and ask only the smallest necessary question.
5. Verify the correction against the violated guidance before reporting it.

Do not treat `wtf` as authorization to broaden the task, discard user changes,
or infer unrelated permanent preferences. Preserve the user's original scope
and continue from the corrected state.
