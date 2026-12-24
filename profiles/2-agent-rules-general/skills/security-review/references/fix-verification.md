# Verify a specific correction

Match the original concern to the current component and version, following moves or renames.
Compare the original case, equivalent supported entry points and a permitted operation that
must still succeed. Check the expected result and persistent state in each relevant case.

Report **fixed in source** only when the evidence covers the original issue and preserves
legitimate behavior. Report **still present** when the original defect remains supported.
Otherwise report **inconclusive** with the missing evidence. Keep any new regression separate.
An issue closure, a green job or the absence of a repeated warning cannot prove the correction.
