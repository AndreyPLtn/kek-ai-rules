# Shorten a guide without losing information

Identify the reader's tasks and the entry point they use. Inventory unique constraints,
exceptions, operational steps and inbound section links before moving text. Respect retention
requirements for history, release notes and decision records.

1. Preserve the project's layout, overview and working start commands. Where no convention
   exists, link standalone guides from `docs/README.md`. When several pages cover one topic,
   link a short `docs/<domain>/README.md` there and put details and examples on separate pages.
   Reuse existing destinations and group material by reader task.
2. Remove duplication and obsolete task chronology from current instructions. Check whether a
   rollout note still defines a compatibility window, recovery step or exception. Preserve
   applicable rules and rationale. Flag uncertain claims for their owner.
3. Follow the old entry point to each retained procedure. Check affected navigation, anchors
   and inbound links, including links within a page. Update authorized callers or preserve
   a stable target where readers still depend on it.

Report where important details moved, any information still hard to reach and the checks
performed. A shorter file alone does not demonstrate a usable guide.
