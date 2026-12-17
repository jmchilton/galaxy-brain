<!-- profile: gx_risk_assessment; model: Claude Opus 5.5; effort: low; reviewed commit: 30d2dcaa16a9ba2ac1c80fcd71de250b74284de3 -->

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). It replaces a broken `shell=True` list invocation (which effectively ran bare `egrep` and appended nothing) with an in-process Python filter in `Sam.merge`, preserving the intended "first file's header plus all non-`@` lines" semantics; reverting is a one-file change and no API, tool, or workflow contract is introduced.
