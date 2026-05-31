---
name: json-schema-builder
description: >-
  Guides Pydantic models and JSON shapes for LLM and API contracts in NutriOS:
  validation, optional fields, enums, and documenting examples for OpenAPI and
  agents. Use when defining API bodies, LLM structured outputs, or shared DTOs.
---

# JSON schema builder (NutriOS)

## When to use

- Defining or changing request/response models, LLM output types, or shared enums.

## Instructions

1. **Single source of truth**: Define shapes in `schemas/`; import from routers, services, and agents.
2. **Validation**: Use constrained types (`Field`, `Literal`, enums) instead of free `dict` where possible.
3. **LLM outputs**: Model what you expect in production; add optional fields for model-added keys if needed, then normalize in a service.
4. **Documentation**: Use `Field(description=...)` for non-obvious fields; helps OpenAPI and future Flutter clients.
5. **Versioning**: If external clients exist, prefer additive changes or explicit API versioning later — note breaking changes in commit/PR text.
6. **Examples**: For complex payloads, add one short example in docstring or tests when the app exists.

## Checklist

- [ ] Required vs optional fields match real model behavior.
- [ ] No secrets in example data.
