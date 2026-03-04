"""
Core application package for the address book API.

The code is intentionally kept straightforward and readable rather than
over‑engineered. Modules are split by concern:

- config: settings and environment handling
- db: database engine and session management
- models: ORM models
- schemas: Pydantic models used at the API boundary
- crud: basic data access helpers
- api: route handlers
"""

