# Orchestration lab profile

This export provides the general engineering workflow and a design study. There is no implemented
external scheduler, runtime state machine, model router or service integration in this bundle.
Do not claim that native subagent settings enforce the design study's proposed runtime guarantees.

Read [the study](../agents_docs/orchestration-analysis.md) only for orchestration research or an
explicit experiment. Keep ordinary development on the general route. Define a bounded question,
comparison point and stopping condition before a pilot. Use existing client capabilities and record
actual recovery/cancellation behavior before building a custom runtime. The MapDev pilot is optional
example material, not a required stack, service connection or workflow for receiving projects.
