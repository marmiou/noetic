# Contributing to Noetic

This document defines the working agreement for changes to Noetic.

## Before implementation

1. Work from the issue's scope and acceptance criteria. Read the full issue before changing code.
2. Turn every acceptance criterion into a concrete verification step. Keep the checklist visible while implementing.
3. If a criterion is ambiguous, blocked, or conflicts with the design, clarify it before proceeding. Do not silently reinterpret or skip it.
4. Keep the change focused on the issue. Propose a separate issue for unrelated work.

## Implementation loop: TDD

Follow this loop for code changes:

1. **Red — write a failing test.** Add or update a focused unit test that expresses the expected behavior. Run it and confirm that it fails for the expected reason.
2. **Green — implement the smallest change.** Write only enough production code to satisfy the test.
3. **Repeat.** Run the focused test again. Add tests for edge cases and validation as needed; continue until the relevant tests pass.
4. **Regression check.** Run the full test suite to ensure existing behavior still works.
5. **Quality checks.** Run the relevant lint, formatting, type-checking, and other project checks before opening or updating the PR.

Do not write implementation first and add tests afterward as a substitute for this loop. If a failing test cannot reasonably be written first (for example, a tooling or documentation-only change), explain why in the PR description and validate the change appropriately.

Never make a test pass by weakening or deleting a meaningful assertion. If a test fails unexpectedly, investigate the cause rather than masking the failure.

## Acceptance criteria are the implementation checklist

Acceptance criteria are not a final review-only activity:

- **Before coding:** identify how each criterion will be demonstrated.
- **During coding:** use the criteria to guide the next test and implementation step. Keep their status current.
- **Before PR review:** verify every criterion individually against the implementation and its evidence.
- **If scope changes:** update the issue/PR description or ask for clarification; do not mark an unmet criterion complete.

A criterion is complete only when its behavior or deliverable has been verified, not merely when related code exists.

## Pull requests

- Open one focused PR per issue and link it with `Closes #<issue-number>`.
- Write a meaningful description: explain the problem, what changed, and important design decisions. Do not leave template prompts unanswered.
- Include test commands and their outcomes. Explicitly explain any checks that could not be run.
- Check off acceptance criteria only after verifying them.
- State whether README or other documentation was updated, or why no update was needed.
- Disclose AI assistance in the PR description and commit message when applicable.

## Documentation

Update `README.md` when setup, usage, architecture, or documented capabilities change. Keep implementation and usage examples accurate. Update other relevant documentation when behavior or contributor workflows change.
