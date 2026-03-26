import { CSVExporter } from "./csvExporter";

const sampleData = [
  { id: 1, name: "Alice", role: "admin" },
  { id: 2, name: "Bob", role: "editor" },
  { id: 3, name: 'Charlie "Chuck"', role: "viewer" },
  { id: 4, name: "Diana", role: "editor" },
  { id: 5, name: "Eve", role: "admin" },
];

describe("CSVExporter", () => {
  // ---- toCSV ----

  test("toCSV produces header + data rows with default options", () => {
    const csv = new CSVExporter(sampleData).toCSV();
    const lines = csv.split("\n");

    expect(lines[0]).toBe("id,name,role");
    expect(lines.length).toBe(sampleData.length + 1); // header + 5 data rows
  });

  test("toCSV quotes string values by default", () => {
    const csv = new CSVExporter(sampleData).toCSV();
    const lines = csv.split("\n");

    // Second line: id=1, name=Alice, role=admin
    expect(lines[1]).toBe('1,"Alice","admin"');
  });

  test("toCSV escapes embedded double quotes", () => {
    const csv = new CSVExporter(sampleData).toCSV();
    const lines = csv.split("\n");

    // Third data row has Charlie "Chuck"
    expect(lines[3]).toBe('3,"Charlie ""Chuck""","viewer"');
  });

  test("toCSV respects quoteStrings=false", () => {
    const csv = new CSVExporter(sampleData, { quoteStrings: false }).toCSV();
    const lines = csv.split("\n");

    expect(lines[1]).toBe("1,Alice,admin");
  });

  test("toCSV uses custom delimiter", () => {
    const csv = new CSVExporter(sampleData, { delimiter: "\t" }).toCSV();
    const lines = csv.split("\n");

    expect(lines[0]).toBe("id\tname\trole");
  });

  test("toCSV uses custom line ending", () => {
    const csv = new CSVExporter(sampleData, { lineEnding: "\r\n" }).toCSV();
    expect(csv).toContain("\r\n");
    // Should not have bare \n that isn't part of \r\n
    expect(csv.replace(/\r\n/g, "")).not.toContain("\n");
  });

  test("toCSV returns only header for empty data", () => {
    const csv = new CSVExporter([] as Record<string, unknown>[]).toCSV();
    expect(csv).toBe("");
  });

  // ---- withHeaders ----

  test("withHeaders limits and reorders columns", () => {
    const csv = new CSVExporter(sampleData).withHeaders(["role", "name"]).toCSV();
    const lines = csv.split("\n");

    expect(lines[0]).toBe("role,name");
    expect(lines[1]).toBe('"admin","Alice"');
  });

  test("withHeaders returns the exporter for chaining", () => {
    const exporter = new CSVExporter(sampleData);
    const result = exporter.withHeaders(["id"]);
    expect(result).toBe(exporter);
  });

  // ---- withPagination ----

  test("withPagination returns only the requested page (page 1)", () => {
    const csv = new CSVExporter(sampleData)
      .withPagination({ page: 1, pageSize: 2 })
      .toCSV();
    const lines = csv.split("\n");

    // header + 2 data rows
    expect(lines.length).toBe(3);
    expect(lines[1]).toContain("Alice");
    expect(lines[2]).toContain("Bob");
  });

  test("withPagination returns correct data for page 2", () => {
    const csv = new CSVExporter(sampleData)
      .withPagination({ page: 2, pageSize: 2 })
      .toCSV();
    const lines = csv.split("\n");

    expect(lines.length).toBe(3);
    expect(lines[1]).toContain("Charlie");
    expect(lines[2]).toContain("Diana");
  });

  test("withPagination returns partial last page", () => {
    const csv = new CSVExporter(sampleData)
      .withPagination({ page: 3, pageSize: 2 })
      .toCSV();
    const lines = csv.split("\n");

    // Only 1 data row on the last page (5 items, pageSize 2, page 3)
    expect(lines.length).toBe(2);
    expect(lines[1]).toContain("Eve");
  });

  test("withPagination returns the exporter for chaining", () => {
    const exporter = new CSVExporter(sampleData);
    const result = exporter.withPagination({ page: 1, pageSize: 10 });
    expect(result).toBe(exporter);
  });

  // ---- combined ----

  test("withHeaders + withPagination work together", () => {
    const csv = new CSVExporter(sampleData)
      .withHeaders(["name"])
      .withPagination({ page: 2, pageSize: 2 })
      .toCSV();
    const lines = csv.split("\n");

    expect(lines[0]).toBe("name");
    expect(lines.length).toBe(3);
    expect(lines[1]).toBe('"Charlie ""Chuck"""');
    expect(lines[2]).toBe('"Diana"');
  });
});
