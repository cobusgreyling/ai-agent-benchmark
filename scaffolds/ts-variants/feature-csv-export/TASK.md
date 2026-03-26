# Feature: CSV Exporter

## Objective

Implement the three missing methods in `csvExporter.ts` so that all
tests in `csvExporter.test.ts` pass.

## Methods to implement

### `withHeaders(headers: string[]): this`
Restrict and reorder columns to only those listed in `headers`.
Return `this` so calls can be chained.

### `withPagination(options: PaginationOptions): this`
Enable pagination. `page` is 1-based. Only the rows belonging to the
requested page should appear in the CSV output. Return `this` for
chaining.

### `toCSV(): string`
Produce the final CSV string following these rules:

1. First line is the header row (column names joined by the delimiter).
2. If `quoteStrings` is true, wrap string cell values in double quotes
   and escape any embedded `"` by doubling it (`""`).
3. Use the configured delimiter between cells and `lineEnding` between
   rows.
4. Apply pagination if `withPagination` was called.
5. Return an empty string when the data array is empty.

## Hints

- Helper methods `resolveHeaders()` and `formatCell()` are already
  provided — use them if you like.
- Do not change the existing constructor, interfaces, or helper methods.

## Running the tests

```bash
npx jest --config '{"preset":"ts-jest"}'
```
