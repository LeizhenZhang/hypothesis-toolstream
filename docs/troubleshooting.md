# Troubleshooting

## The parser reports an identity mismatch

Keep call indices and stable IDs separate. Later deltas in the supported profile omit repeated IDs and names.

## State leaks across generated cases

Supply a parser_factory that returns a fresh callable for each case.

## A failure export needs a reference

Expose a trusted pure adapter as an importable module:callable, then supply parser_ref.

For a reproducible issue, include the installed version, relevant options, expected behavior and a small synthetic input.
