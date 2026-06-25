import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";


const baseDir = path.dirname(fileURLToPath(import.meta.url));
const outputDir = path.join(baseDir, "output");
const dashboardJsonPath = path.join(outputDir, "dashboard_data.json");
const dashboardPath = path.join(outputDir, "task2_dashboard_mockup.xlsx");


function colName(index) {
  let value = index + 1;
  let name = "";
  while (value > 0) {
    const remainder = (value - 1) % 26;
    name = String.fromCharCode(65 + remainder) + name;
    value = Math.floor((value - 1) / 26);
  }
  return name;
}


function address(row, col) {
  return `${colName(col)}${row + 1}`;
}


function rangeAddress(startRow, startCol, rowCount, colCount) {
  return `${address(startRow, startCol)}:${address(startRow + rowCount - 1, startCol + colCount - 1)}`;
}


function valueForFormat(item) {
  if (item.format === "currency") return Number(item.value);
  if (item.format === "percent") return Number(item.value);
  return item.value;
}


function writeTable(sheet, startRow, startCol, headers, rows) {
  const values = [headers, ...rows];
  const target = sheet.getRange(rangeAddress(startRow, startCol, values.length, headers.length));
  target.values = values;
  return target;
}


function recordsToRows(records, columns) {
  return records.map((record) => columns.map((column) => record[column.key]));
}


function trySetFormatting(range, options = {}) {
  try {
    if (options.bold !== undefined) range.format.font.bold = options.bold;
    if (options.fontSize !== undefined) range.format.font.size = options.fontSize;
    if (options.fontColor !== undefined) range.format.font.color = options.fontColor;
    if (options.fillColor !== undefined) range.format.fill.color = options.fillColor;
    if (options.numberFormat !== undefined) range.numberFormat = options.numberFormat;
  } catch {
    // Formatting support can vary by renderer. Values and charts remain the source of truth.
  }
}


async function main() {
  const data = JSON.parse(await fs.readFile(dashboardJsonPath, "utf8"));
  const workbook = Workbook.create();

  const dashboard = workbook.worksheets.add("Dashboard");
  const monthlySheet = workbook.worksheets.add("Monthly Trend");
  const categorySheet = workbook.worksheets.add("Category Summary");
  const sqlSheet = workbook.worksheets.add("SQL Summary");
  const sampleSheet = workbook.worksheets.add("Data Sample");

  dashboard.getRange("A1:F1").values = [["Task 2 Sales BI Dashboard", "", "", "", "", ""]];
  dashboard.getRange("A2:F2").values = [["EDA, SQL business questions, and dashboard mock-up based on the Task 1 cleaned dataset.", "", "", "", "", ""]];
  trySetFormatting(dashboard.getRange("A1:F1"), { bold: true, fontSize: 18, fontColor: "#FFFFFF", fillColor: "#1F4E78" });
  trySetFormatting(dashboard.getRange("A2:F2"), { fontColor: "#1F4E78" });

  const kpiRows = data.kpis.map((item) => [item.metric, valueForFormat(item)]);
  writeTable(dashboard, 3, 0, ["KPI", "Value"], kpiRows);
  trySetFormatting(dashboard.getRange("A4:B4"), { bold: true, fontColor: "#FFFFFF", fillColor: "#305496" });

  const monthlyColumns = [
    { key: "order_month", label: "Month" },
    { key: "orders", label: "Orders" },
    { key: "active_customers", label: "Active Customers" },
    { key: "realized_sales", label: "Realized Sales" },
    { key: "avg_order_value", label: "Avg Order Value" },
  ];
  writeTable(dashboard, 3, 3, monthlyColumns.map((c) => c.label), recordsToRows(data.monthly_trend, monthlyColumns));
  trySetFormatting(dashboard.getRange("D4:H4"), { bold: true, fontColor: "#FFFFFF", fillColor: "#305496" });

  const categoryColumns = [
    { key: "product_category", label: "Category" },
    { key: "orders", label: "Orders" },
    { key: "units_sold", label: "Units" },
    { key: "realized_sales", label: "Realized Sales" },
    { key: "return_rate", label: "Return Rate" },
    { key: "cancellation_rate", label: "Cancel Rate" },
  ];
  writeTable(dashboard, 12, 0, categoryColumns.map((c) => c.label), recordsToRows(data.category_summary, categoryColumns));
  trySetFormatting(dashboard.getRange("A13:F13"), { bold: true, fontColor: "#FFFFFF", fillColor: "#305496" });

  const productColumns = [
    { key: "product_name", label: "Top Product" },
    { key: "product_category", label: "Category" },
    { key: "orders", label: "Orders" },
    { key: "units_sold", label: "Units" },
    { key: "realized_sales", label: "Realized Sales" },
  ];
  writeTable(dashboard, 20, 0, productColumns.map((c) => c.label), recordsToRows(data.top_products, productColumns));
  trySetFormatting(dashboard.getRange("A21:E21"), { bold: true, fontColor: "#FFFFFF", fillColor: "#305496" });

  const channelColumns = [
    { key: "sales_channel", label: "Channel" },
    { key: "orders", label: "Orders" },
    { key: "customers", label: "Customers" },
    { key: "realized_sales", label: "Realized Sales" },
    { key: "delivery_rate", label: "Delivery Rate" },
  ];
  writeTable(dashboard, 28, 0, channelColumns.map((c) => c.label), recordsToRows(data.channel_summary, channelColumns));
  trySetFormatting(dashboard.getRange("A29:E29"), { bold: true, fontColor: "#FFFFFF", fillColor: "#305496" });

  dashboard.charts.add("line", {
    title: "Monthly Realized Sales",
    categories: data.monthly_trend.map((row) => row.order_month),
    series: [{ name: "Realized Sales", values: data.monthly_trend.map((row) => Number(row.realized_sales)) }],
    hasLegend: false,
    dataLabels: { showValue: false },
    from: { row: 10, col: 7 },
    extent: { widthPx: 520, heightPx: 260 },
    yAxis: { title: { text: "Sales" } },
  });

  dashboard.charts.add("ColumnClustered", {
    title: "Realized Sales by Category",
    categories: data.category_summary.map((row) => row.product_category),
    series: [{ name: "Realized Sales", values: data.category_summary.map((row) => Number(row.realized_sales)) }],
    hasLegend: false,
    dataLabels: { showValue: false },
    from: { row: 25, col: 7 },
    extent: { widthPx: 520, heightPx: 260 },
    yAxis: { title: { text: "Sales" } },
  });

  writeTable(
    monthlySheet,
    0,
    0,
    monthlyColumns.map((c) => c.label),
    recordsToRows(data.monthly_trend, monthlyColumns),
  );
  monthlySheet.charts.add("line", {
    title: "Monthly Orders and Realized Sales",
    categories: data.monthly_trend.map((row) => row.order_month),
    series: [
      { name: "Realized Sales", values: data.monthly_trend.map((row) => Number(row.realized_sales)) },
      { name: "Orders", values: data.monthly_trend.map((row) => Number(row.orders)) },
    ],
    hasLegend: true,
    legend: { position: "bottom" },
    from: { row: 2, col: 7 },
    extent: { widthPx: 580, heightPx: 300 },
  });

  writeTable(
    categorySheet,
    0,
    0,
    categoryColumns.map((c) => c.label),
    recordsToRows(data.category_summary, categoryColumns),
  );
  categorySheet.charts.add("ColumnClustered", {
    title: "Category Realized Sales",
    categories: data.category_summary.map((row) => row.product_category),
    series: [{ name: "Realized Sales", values: data.category_summary.map((row) => Number(row.realized_sales)) }],
    hasLegend: false,
    from: { row: 2, col: 8 },
    extent: { widthPx: 560, heightPx: 300 },
  });

  const paymentColumns = [
    { key: "payment_method", label: "Payment Method" },
    { key: "orders", label: "Orders" },
    { key: "realized_sales", label: "Realized Sales" },
    { key: "avg_order_value", label: "Avg Order Value" },
  ];
  writeTable(sqlSheet, 0, 0, paymentColumns.map((c) => c.label), recordsToRows(data.payment_summary, paymentColumns));
  const statusColumns = [
    { key: "order_status", label: "Order Status" },
    { key: "orders", label: "Orders" },
    { key: "booked_net_sales", label: "Booked Net Sales" },
    { key: "realized_sales", label: "Realized Sales" },
  ];
  writeTable(sqlSheet, 8, 0, statusColumns.map((c) => c.label), recordsToRows(data.status_summary, statusColumns));
  const cityColumns = [
    { key: "city", label: "City" },
    { key: "orders", label: "Orders" },
    { key: "customers", label: "Customers" },
    { key: "realized_sales", label: "Realized Sales" },
  ];
  writeTable(sqlSheet, 15, 0, cityColumns.map((c) => c.label), recordsToRows(data.city_summary, cityColumns));

  const sampleColumns = Object.keys(data.cleaned_sample[0]);
  writeTable(sampleSheet, 0, 0, sampleColumns, data.cleaned_sample.map((row) => sampleColumns.map((column) => row[column])));

  const dashboardInspect = await workbook.inspect({
    kind: "table",
    range: "Dashboard!A1:H34",
    include: "values,formulas",
    tableMaxRows: 35,
    tableMaxCols: 8,
  });
  console.log(dashboardInspect.ndjson.slice(0, 1200));

  const formulaErrors = await workbook.inspect({
    kind: "match",
    searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
    options: { useRegex: true, maxResults: 100 },
    summary: "final formula error scan",
  });
  console.log(formulaErrors.ndjson || "No formula errors found.");

  await workbook.render({ sheetName: "Dashboard", range: "A1:N42", scale: 1 });
  await workbook.render({ sheetName: "Monthly Trend", range: "A1:N20", scale: 1 });
  await workbook.render({ sheetName: "Category Summary", range: "A1:N18", scale: 1 });
  await workbook.render({ sheetName: "SQL Summary", range: "A1:G28", scale: 1 });
  await workbook.render({ sheetName: "Data Sample", range: "A1:T27", scale: 1 });

  await fs.mkdir(outputDir, { recursive: true });
  const output = await SpreadsheetFile.exportXlsx(workbook);
  await output.save(dashboardPath);
  console.log(`Dashboard workbook: ${dashboardPath}`);
}


main().catch((error) => {
  console.error(error);
  process.exit(1);
});
