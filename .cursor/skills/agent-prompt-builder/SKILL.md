---
name: agent-prompt-builder
description: >-
  Guides LangChain or CrewAI-style agent design for NutriOS: system prompts, tool
  boundaries, safety framing for nutrition advice, and handing structured results
  to services. Use when creating or revising agents, tools, or multi-step flows.
---

# Agent prompt builder (NutriOS)

## When to use

- New agent, chain, crew, or tool definitions.
- Tightening instructions for JSON-only or tool-based outputs.

## Instructions

1. **Placement**: Keep agent graphs, runners, and prompt templates under `agents/`.
2. **Separation**: Agents call services or `rag/` through narrow interfaces; avoid circular imports with `api/`.
3. **Nutrition scope**: Prefer coaching language; avoid diagnosing or prescribing medications. Encourage consulting professionals for medical conditions.
4. **Structured output**: Prefer schemas defined in `schemas/`; validate model output before persisting or returning to clients.
5. **Prompts**: Version important prompt text (comments or constants) so changes are reviewable. Keep prompts readable; avoid huge one-line strings when a short template + variables is clearer.
6. **Safety**: Do not put API keys in prompts or logs.

## Checklist

- [ ] Output is validated structured data at the boundary.
- [ ] Clear fallback when the model refuses or returns invalid JSON.
