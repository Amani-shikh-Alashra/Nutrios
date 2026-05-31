---
name: nutrition-logic-helper
description: >-
  Guides domain-level nutrition coaching logic in NutriOS: goals, macros,
  meal patterns, disclaimers, and edge cases while keeping logic in services and
  schemas. Use when implementing recommendations, scoring, or rule-based checks
  (not raw LLM prose).
---

# Nutrition logic helper (NutriOS)

## When to use

- Translating user goals into computable rules or structured plans.
- Reviewing suggestions for safety and appropriateness for a coaching product.

## Instructions

1. **Location**: Put deterministic rules, calculations, and validators in `services/` (or a dedicated `domain/` submodule later if needed). Keep HTTP and LLM wiring out of pure logic.
2. **Transparency**: Prefer explaining constraints in user-facing copy generated from structured data, not only from opaque model text.
3. **Edge cases**: Allergies, intolerances, pregnancy, eating disorders, pediatric use — flag for professional referral or refuse automated coaching where appropriate.
4. **Units**: Be explicit (kcal vs cal, g vs oz); centralize conversions in `utils/` if reused.
5. **LLM + logic**: Use the LLM for language and personalization; use code for invariants (e.g. macro sums, min/max calories) when possible.
6. **Regulatory tone**: Avoid medical claims; position as educational coaching unless compliance scope changes.

## Checklist

- [ ] Logic is testable without calling an LLM.
- [ ] Sensitive cases have a safe default response path.
