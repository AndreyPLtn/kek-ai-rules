# Review the selected Git state

Resolve the requested revisions in each repository. Keep the target, merge base and reviewed
head distinct. Use the supplied snapshot within its limits when Git objects are unavailable.
Do not switch branches or silently substitute the current checkout.

For every comparison, reconcile the requested paths from `git diff --name-status -z` with
the patches for the same endpoints and filters. Use `--no-ext-diff --no-textconv` on patch
commands, including staged and working comparisons. Local conversions can hide changed content.
Check empty or missing patches against raw objects, file modes, rename metadata, binary and
submodule entries as applicable. Report unresolved omissions. These options do not isolate
an untrusted checkout. Use trusted Git settings and avoid candidate-controlled helpers.

- For the contribution since divergence, compare `git diff --no-ext-diff --no-textconv <target>...<head>`. Read changed
  files and callers with `git show <head>:<path>`. Inspect deletions and old names at the
  merge base. For an explicit two-endpoint comparison use the supplied left revision instead.
- For staged changes use `git diff --no-ext-diff --no-textconv --cached` and read the index with
  `git show :<path>`. Without revisions or `--cached`, diff compares unstaged tracked changes
  with the index. To include a branch and its tracked working changes, compare to the merge base.
  Check relevant untracked files separately when the request includes working files.
- For a list of selected files, preserve exact repository-relative names. From the repository
  root, use `git diff --name-status -z` with the intended revisions. Read NUL-separated
  records, including both names for renames and copies. Pass each approved name
  as one argument after `--` with `git --literal-pathspecs diff --no-ext-diff --no-textconv`. A filename like `calc[12].txt`
  can otherwise select additional files. If filtering leaves no names, skip the diff command.
  An empty argument list after `--` would remove the restriction.
  Check the resulting paths against the approved file set before reading patches. A literal
  path can still select descendants when a file becomes a directory. For such a collision
  compare the exact entries on each side, treating a missing file as a deletion or addition.
  Keep descendants out of scope unless the user included them.
- Inspect symlink changes as link targets recorded in Git. For working files, check path
  components before reading. Do not follow links supplied by the change. Report excluded,
  unavailable or truncated evidence and its effect on the review.

These are command patterns. Use the resolved identifiers and pass paths as data.
