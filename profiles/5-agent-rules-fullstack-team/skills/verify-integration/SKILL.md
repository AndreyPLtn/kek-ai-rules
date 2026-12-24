---
name: verify-integration
description: Verify joined behavior across clients and servers, message producers and consumers or separately implemented modules after a contract change or mismatch. Skip isolated unit and layout changes.
---

# Verify integration

When using `api`, `ci` or `observability` sources, bind each result to the tested
versions, environment and scenario. Separate the published contract, a successful job,
and evidence that the actual consumer and provider exchanged the expected data.

Follow the active role, project workflow and authorized resources. Derive expectations from the
original task and canonical contract; implementation reports help locate work but cannot define success.

Identify consumer, provider, agreed version/comparison point and integration owner. Read actual call
sites, serialization/parsing and relevant fixtures. Include semantics that matter: omitted/default
values, errors, permissions, pagination, ordering, retries or compatibility. A schema match alone does
not establish behavioral agreement. Do not invent missing domain rules.

For HTTP failures, compare the status and public error body with the contract and the client's
actual handling. For supplied HTTP captures use only pre-sanitized excerpts. Match the
request and response to the same operation and effective role. Check for redirects or
session loss before interpreting the result. Do not replay captured requests.
For changes to message delivery, routing or handlers, follow
[message contracts](references/message-contracts.md).

Separate the declared contract, generated snapshot or fixture, actual producer and consumer code,
and observations of a running pair. A field missing from a snapshot may already be handled by the
parser. Check the resolved versions and whether the mismatch changes an observable outcome.
For reconnects, compare the last committed cursor with replayed events, omissions, duplicates
and the final visible state. Check that a distinct legitimate event still reaches the consumer.

Determine which components are real and which are mocked. Use documented commands and isolated
data/services when available; coordinate ports, migrations, schemas and fixtures. Do not write
production data or call live AI providers to obtain integration evidence.

Choose a representative complete path and consequential negative/recovery cases. Observe the real
request, provider response and consumer behavior, including data/state after success or failure.
Check required auth/validation with authorized identities; no credentials belong in reports.

Compare fixtures with actual provider output and consumer parsing. Check old/new combinations where
compatibility is promised, and generated clients against their source contract when affected. A passing
mock-only test or two separate `ACCEPTED` results cannot establish a working joined path.
If both sides agree with the same faulty example, trace the disputed input to the final outcome
and check it against the owning rule. Identify every affected result that needs revalidation.

If the contract changes during parallel work, identify invalidated outputs and recheck them against
the new comparison point. Return production defects to their author through the integration owner;
do not silently patch an unowned shared file or weaken a fixture to match a defect.

Report the scenario, contract revision, real/mocked participants, commands/results, significant
request/response evidence, skips and risk. Avoid unnecessary full payloads. If the provider or
environment is unavailable, report the missing evidence and useful completed checks; do not label
a fixture demonstration or source review live integration.
