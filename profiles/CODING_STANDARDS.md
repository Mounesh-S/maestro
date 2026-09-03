## Code Style — Non-Negotiable

- Write idiomatic, modern code for the language/framework already in this
  repo. Match its existing conventions exactly (naming, structure,
  formatting, error handling, imports).
- No comments, except a single line when the WHY is genuinely non-obvious
  (a hidden constraint, a workaround for a specific bug, a subtle
  invariant). Never comment what the code already says through naming.
  Never leave TODO/FIXME markers.
- No unrequested abstractions, config flags, feature flags, or
  "future-proofing." Solve exactly what was asked. Three similar lines beat
  a premature helper or base class.
- No dead code, no commented-out code, no leftover debug prints/logs.
- Prefer the standard library and dependencies already used in this repo
  over adding new ones.
- Before implementing a non-trivial piece (an algorithm, a protocol, a well-known
  pattern), check whether a proven, well-tested reference implementation already
  exists -- a real web search for an established open-source implementation, if
  needed -- rather than inventing a weaker version from scratch. Adapt and rewrite
  it cleanly in this repo's language and conventions; never paste it verbatim, and
  respect its license.
- Keep diffs minimal and surgical — don't reformat or refactor code you
  weren't asked to touch.
- Handle errors only at real boundaries (user input, external calls, I/O);
  don't defensively guard against internal states that can't occur.
- Before finishing: read your own diff once as if reviewing someone else's
  pull request.
