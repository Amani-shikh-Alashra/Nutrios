---
name: fastapi-endpoint-builder
description: >-
  Guides creation of FastAPI routes with clean architecture: routers delegate to
  services, Pydantic request/response schemas, dependencies for auth/config, and
  consistent HTTP errors. Use when adding or changing API endpoints, dependencies,
  or OpenAPI-exposed models in this NutriOS backend.
---

# FastAPI endpoint builder (NutriOS)

## When to use

- New route groups, path operations, or dependency wiring.
- Refactoring fat handlers into services + schemas.

## Instructions

1. **Router**: Define path operations in `routers/` or `api/`. Keep handlers short: validate input (Pydantic), call one service function, map result to response model.
2. **Schemas**: Put request/response bodies in `schemas/`. Reuse models across routes when the shape is identical.
3. **Services**: Business rules and orchestration live in `services/`. Routers should not call ChromaDB or LLMs directly.
4. **Dependencies**: Inject settings, DB sessions, and user context via `Depends()`, not global singletons hidden in modules.
5. **Errors**: Use `HTTPException` or a small shared error helper; avoid leaking stack traces or secrets in responses.
6. **Types**: Annotate handler parameters and service public methods.

## Checklist before finishing

- [ ] No secrets in code.
- [ ] Response model matches OpenAPI expectations.
- [ ] Service layer holds non-trivial logic.

## Examples (patterns only)

- Handler: parse body → `service.create_meal_plan(...)` → return `MealPlanResponse`.
- List endpoint: pagination params in a Pydantic model; service returns typed page object.
