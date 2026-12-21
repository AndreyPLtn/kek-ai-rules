# Follow a request or event across boundaries

Choose an observable input and expected outcome. Identify the owning contract and a comparison
point for each participant. Establish which implementation is selected by configuration, a lockfile
or runtime evidence. Keep deployment assumptions explicit.

- Trace the producer's value, serialization, transport, handler, state change and consumer parser
  up to the observed result. Cite both ends of each relevant edge. Distinguish a request from
  data flowing back to the caller. Stop expanding the graph when the question is answered.
- Compare field names, omitted versus null values, defaults, errors, versions and relevant flags.
  For streams, follow the last committed cursor through disconnect, replay, deduplication and display.
  Test a second legitimate event as well as a duplicate when checking suppression.
- Identify the first boundary where the evidence diverges. Give competing explanations if the
  path cannot be observed. Name a trace or test and the result that would refute the leading one.
  Separate code inspection, captured traffic, synthetic fixtures and a live interaction.
