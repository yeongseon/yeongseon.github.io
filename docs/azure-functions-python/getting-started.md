---
title: Install Azure Functions Python developer tools
description: Get started with the Azure Functions Python DX Toolkit — install focused PyPI packages for OpenAPI, validation, and logging, and build a documented HTTP API.
---

# Getting Started

The toolkit contains independent developer tools for Azure Functions Python. Install only the packages you need; the Cookbook is a collection of examples, not a PyPI package. These community-maintained tools complement the official Azure Functions SDK and Core Tools rather than replacing them.

| If you need to… | Start with |
| --- | --- |
| Generate OpenAPI or Swagger documentation for HTTP triggers | [azure-functions-openapi](https://pypi.org/project/azure-functions-openapi/) |
| Validate HTTP request and response data | [azure-functions-validation](https://pypi.org/project/azure-functions-validation/) |
| Add invocation-aware structured logging | [azure-functions-logging](https://pypi.org/project/azure-functions-logging/) |
| Diagnose project configuration before deployment | [azure-functions-doctor](https://pypi.org/project/azure-functions-doctor/) |
| Scaffold a new Functions Python project | [azure-functions-scaffold](https://pypi.org/project/azure-functions-scaffold/) |
| Find runnable examples and architecture patterns | [Azure Functions Python Cookbook](/azure-functions-python/cookbook/) |

Check the linked package documentation for supported Python versions, installation options, and limitations.

## Build a documented HTTP API

Use [**OpenAPI**](/azure-functions-python/openapi/) + [**Validation**](/azure-functions-python/validation/) + [**Logging**](/azure-functions-python/logging/) for OpenAPI / Swagger UI, typed request validation,
consistent error responses, and invocation-aware logs.

```bash
pip install azure-functions-openapi azure-functions-validation azure-functions-logging
```

## Check your project before deployment

Use [**Doctor**](/azure-functions-python/doctor/) for Python version checks, dependency checks, `host.json` checks, common
misconfiguration detection, and CI-friendly diagnostics.

```bash
pip install azure-functions-doctor
```

## Start a new project faster

Use [**Scaffold**](/azure-functions-python/scaffold/) + [**Cookbook**](/azure-functions-python/cookbook/) for project templates, recommended folder structure, practical
examples, and reusable patterns.

```bash
pip install azure-functions-scaffold
```

## Explore advanced serverless patterns

Use [**DB**](/azure-functions-python/db/) + [**LangGraph**](/azure-functions-python/langgraph/) for DB-oriented workflow experiments, pseudo-trigger patterns, and
LangGraph workflow hosting patterns.

---

## Recommended flow

```text
Scaffold → Validation → OpenAPI → Logging → Doctor → Deploy
```

Each package has its own documentation. Start from the [toolkit overview](index.md) to pick
the right tool for your task.

---

## Related official resources

- [Azure Functions documentation](https://learn.microsoft.com/azure/azure-functions/)
- [Azure Functions Python developer guide](https://learn.microsoft.com/azure/azure-functions/functions-reference-python)
- [Azure Functions Core Tools](https://github.com/Azure/azure-functions-core-tools)
- [Azure Functions Python library](https://github.com/Azure/azure-functions-python-library)
