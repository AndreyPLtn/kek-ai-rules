# When a check conflicts with the contract

Reproduce the smallest discrepancy. Work out the expected result for that same input from the
owning rule, then try a different representative input. Distinguish an implementation error from
a faulty assertion, fixture, runner or unresolved requirement. A new input alone can miss a defect
confined to the original case.

Preserve the check's ability to detect the defect. Change an incorrect test only within your
assignment and justify the new expectation from the contract. Where practical show that the
corrected check rejects a known bad result and accepts the intended one. Never silence the failure
by narrowing selection, weakening assertions or substituting a mock for the behavior at issue.

Report the command result separately from contract compliance. For an unresolved conflict, name
the input, expected and observed results, source and remaining decision or repair. Withhold
acceptance for the affected scope, route the discrepancy to its owner and continue independent work.
