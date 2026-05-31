---
name: api-integration-helper
description: >-
  Guides integrating external HTTP APIs (LLM providers, food databases, webhooks)
  in NutriOS: timeouts, retries, typed clients, error mapping, and secrets via
  settings. Use when adding SDK calls, REST clients, or background jobs that
  call third parties.
---

# API integration helper (NutriOS)

## When to use

- New external API client, webhook receiver, or retry/backoff policy.
- Wiring LLM provider SDKs without scattering configuration.

## Instructions

1. **Configuration**: Base URLs, API keys, and org ids from environment/settings; support switching providers via config.
2. **Module home**: Small dedicated client modules (e.g. `integrations/<vendor>.py` or under `services/` if tiny); avoid duplicating HTTP setup in every service.
3. **Resilience**: Set timeouts; prefer bounded retries on idempotent reads; do not blindly retry on 4xx.
4. **Errors**: Map vendor errors to application exceptions the service layer can handle; log request ids without logging secrets or full PII.
5. **Types**: Wrap raw JSON in Pydantic models at the boundary when shapes are stable.
6. **Testing**: Design for injectable clients or interfaces so tests can mock HTTP without network.

## Checklist

- [ ] No API keys in code, logs, or committed fixtures.
- [ ] Clear failure behavior for UI/API consumers.
