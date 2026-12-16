# Check message delivery and effects

Select the cases affected by the change. Use the project's delivery guarantees and failure
policy. Identify the producer, destination, routing rule, schema version and handler. Compare
the meaning of the event or command on both sides, including existing subscribers when a
destination or type is reused.

- Trace a valid message through routing, decoding, handling and the committed effect. Check the
  identity used for deduplication separately from a transport attempt ID. When retries must be
  idempotent, repeat the same operation after a partial failure and verify the effect occurs
  once. A distinct valid operation must still succeed.
- For a malformed or unsupported message, check rejection, persistent state and the next valid
  delivery. Distinguish a permanent rejection from a temporary failure eligible for retry.
- Where retries apply, check recovery and exhaustion. Compare the observed attempts with the
  configured policy, including when a delivery is acknowledged. If the project specifies a
  dead-letter queue or another failure destination, verify the final destination and the
  identifiers needed to correlate the failure.

Report the observed effects and participants. Handler tests can establish local behavior.
Keep broker routing, redelivery and persistence open wherever the evidence stops at a mock.
