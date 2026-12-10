# ADR 8: Shared tables with tenant_id over one database per customer
Status: accepted

## Context
PolicyDesk serves multiple organisations (tenants) with strict data isolation, low per-user pricing, and a small engineering team.

## Options
One database per customer; one schema per customer; shared tables with a mandatory `tenant_id` column.

## Decision
Shared tables with `tenant_id` on every business row, enforced in repository queries today and PostgreSQL Row Level Security next.

## Consequences
Schema migrations, backups, monitoring, and connection pooling stay simple and cheap as tenants grow. A missing `WHERE tenant_id = ?` bug in application code would risk data leaks, which is countered by centralizing SQL in `app/repo.py`, automated isolation tests, and PostgreSQL `FORCE ROW LEVEL SECURITY` when moving off SQLite.

## Revisit when
A regulated enterprise customer contractually mandates physical database separation or single-tenant encryption keys.
