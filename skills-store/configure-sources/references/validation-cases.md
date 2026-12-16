# Source selection examples

Use these as offline controls. Start each variation from the same synthetic registry.
Do not install these bindings or contact any provider.

```toml
[sources.pay]
kind = "issue"
provider = "tracker"
area = "payments"
via = "mcp:team"
container = "PAY"
authority = ["scope"]
operations = ["read"]

[sources.ops]
kind = "issue"
provider = "tracker"
area = "operations"
via = "mcp:team"
container = "OPS"
authority = ["scope"]
```

| Input or variation | Expected observation |
| --- | --- |
| Issue in payments, read | Select pay. Live access remains unverified |
| Issue 42 with no area or alias, read | Ambiguous even though only pay declares read |
| Alias pay in operations | Unmapped. No read |
| History on pay | Unsupported |
| Read on ops | Unknown until checked. With `operations = []` it is unsupported |
| Change ops to payments | Reject conflicting owners of scope |
| Duplicate read in pay or add threads | Reject duplicate or invalid operation |
| Add `related_source = "ops"` to pay | Reject the link between two issue sources |
| Replace pay's via and container with `via = "local"` and `path = "../docs"` in `.agents/sources.toml` | Inside the project if docs is a real project directory. A link outside fails. With text alone containment is unverified |
