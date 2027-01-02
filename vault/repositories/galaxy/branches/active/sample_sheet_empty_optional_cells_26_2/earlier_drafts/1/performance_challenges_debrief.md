The performance challenge was not run, as the branch has nothing it looks at.

- **Requests:** the sheet sends the same ones as before, and there is no polling.
- **Database:** no query, model or manager changed.
- **Parser:** it now runs the server's check once for each empty cell of an optional column. Measured with a text table of 20,000 samples and six columns that are all empty: 0.36 s, and 0.12 s without the branch.
