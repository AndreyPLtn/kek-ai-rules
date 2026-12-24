# Identify the boundary

Use the applicable project policy, accepted contracts and current source. Reuse an existing
model only for the same scope, revision and relevant configuration. Keep a short working note
unless the user requests a document.

- What data, action or guarantee needs protection? Who owns the decision?
- Which identities and permissions does the supported scenario assume? Which values are
  supplied by a caller and which come from a trusted source?
- Where do data or permissions cross a component boundary? Which component enforces the rule?
- What should a permitted operation return or change? What must remain unchanged on denial
  or failure? Identify evidence for both outcomes.

Record disagreements between intended policy and implementation. Leave unknown deployment
settings explicit. Do not invent actors, public exposure or accepted exceptions.
