
def get_cell_style(header: str, value: Any) -> str:
    if header == "option_type":
        option_type = str(value or "").strip().lower()
        if option_type == "ce":
            return "background:#16a34a;color:white;font-weight:600;"
        if option_type == "pe":
            return "background:white;color:#dc2626;font-weight:600;"
        return ""

    if header == "oi":
        try:
            oi_value = float(value)
        except (TypeError, ValueError):
            return ""
        if oi_value < 0:
            return "color:#dc2626;font-weight:600;"
        return "color:#111827;font-weight:600;"

    if header == "oi_change":
        try:
            oi_change_value = float(value)
        except (TypeError, ValueError):
            return ""
        if oi_change_value < 0:
            return "color:#dc2626;font-weight:700;"
        return "color:#16a34a;font-weight:700;"

    if header == "vol_change":
        try:
            vol_change = float(value)
        except (TypeError, ValueError):
            return ""
        if vol_change < 0:
            return "background:#dc2626;color:white;font-weight:600;"
        return ""

    if header == "price_position":
        if isinstance(value, str) and "above" in value.lower():
            return "background:#16a34a;color:white;font-weight:600;"
        return "background:#dc2626;color:white;font-weight:600;"

    if header == "volume_ma_15":
        if isinstance(value, str) and "above" in value.lower():
            return "background:#16a34a;color:white;font-weight:600;"
        return "background:#dc2626;color:white;font-weight:600;"

    if header == "volume_ma_5":
        if isinstance(value, str) and "above" in value.lower():
            return "background:#16a34a;color:white;font-weight:600;"
        return "background:#dc2626;color:white;font-weight:600;"

    if header == "today_price_change_pct":
        try:
            change = float(value)
        except (TypeError, ValueError):
            return ""
        if change > 0:
            return "background:#16a34a;color:white;font-weight:600;"
        return "background:#dc2626;color:white;font-weight:600;"

    return ""


def to_html(rows: List[Dict[str, Any]], selected_expiry: Optional[str], source_path: Optional[Path] = None) -> str:
    expiry_values = sorted({row.get("expiry_date") for row in rows if row.get("expiry_date")})
    resolved_source_path = source_path or Path(__file__).resolve()
    source_path_text = html.escape(str(resolved_source_path))
    headers = [
        "updated_at",
        "symbol",
        "dhan_sec_id",
        "expiry_date",
        "strike",
        "option_type",
        "ltp",
        "delta",
        "theta",
        "oi",
        "oi_change",
        "volume",
        "vol_change",
        "top_bid_quantity",
        "price_position",
        "today_price_change_pct",
        "volume_ma_15",
        "volume_ma_5",
    ]

    filter_options = ["<option value=\"\">All expiries</option>"]
    for expiry in expiry_values:
        selected = " selected" if expiry == selected_expiry else ""
        filter_options.append(f'<option value="{html.escape(str(expiry))}"{selected}>{html.escape(str(expiry))}</option>')

    body_rows = []
    for row in rows:
        cells = []
        for header in headers:
            value = row.get(header)
            text = format_value(value)
            escaped_text = html.escape(text)
            escaped_value = html.escape(text)
            style = get_cell_style(header, value)
            style_attr = f' style="{style}"' if style else ""
            cells.append(f'<td data-value="{escaped_value}"{style_attr}>{escaped_text}</td>')
        body_rows.append(f'<tr data-expiry="{html.escape(str(row.get("expiry_date") or ""))}">{"".join(cells)}</tr>')

    return f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\">
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
  <title>Option Indicators Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; background: #f6f8fb; color: #122033; }}
    .panel {{ background: white; border-radius: 14px; padding: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.07); }}
    h1 {{ margin-top: 0; font-size: 24px; }}
    .toolbar {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }}
    select {{ padding: 8px 10px; border-radius: 8px; border: 1px solid #cbd5e1; font-size: 14px; }}
    .table-wrap {{ max-height: 70vh; overflow: auto; border: 1px solid #e2e8f0; border-radius: 10px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ border: 1px solid #e2e8f0; padding: 8px 10px; text-align: left; }}
    thead th {{ position: sticky; top: 0; z-index: 2; background: #0f172a; color: white; cursor: pointer; user-select: none; }}
    tr:nth-child(even) td {{ background: #f8fafc; }}
    .meta {{ color: #475569; font-size: 12px; margin-bottom: 12px; }}
    .badge {{ display: inline-block; padding: 3px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; background: #dbeafe; color: #1d4ed8; }}
  </style>
</head>
<body>
  <div class=\"panel\">
    <h1>Option Indicators Report</h1>
    <div class=\"meta\">Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} · Sorted by OI descending by default</div>
    <div class=\"meta\"><strong>Source file:</strong> {source_path_text}</div>
    <div class=\"toolbar\">
      <label for=\"expiryFilter\">Expiry: <select id=\"expiryFilter\">{' '.join(filter_options)}</select></label>
      <span class=\"badge\">Rows: {len(rows)}</span>
    </div>
    <div class=\"table-wrap\">
    <table id=\"optionTable\">
      <thead>
        <tr>
          <th data-sortable=\"true\" data-column=\"0\">Updated At</th>
          <th data-sortable=\"true\" data-column=\"1\">Symbol</th>
          <th data-sortable=\"true\" data-column=\"2\">Dhan Sec ID</th>
          <th data-sortable=\"true\" data-column=\"3\">Expiry</th>
          <th data-sortable=\"true\" data-column=\"4\">Strike</th>
          <th data-sortable=\"true\" data-column=\"5\">Type</th>
          <th data-sortable=\"true\" data-column=\"6\">LTP</th>
          <th data-sortable=\"true\" data-column=\"7\">Delta</th>
          <th data-sortable=\"true\" data-column=\"8\">Theta</th>
          <th data-sortable=\"true\" data-column=\"9\">OI</th>
          <th data-sortable=\"true\" data-column=\"10\">OI Change</th>
          <th data-sortable=\"true\" data-column=\"11\">Volume</th>
          <th data-sortable=\"true\" data-column=\"12\">Vol Change</th>
          <th data-sortable=\"true\" data-column=\"13\">Top Bid Qty</th>
          <th data-sortable=\"true\" data-column=\"14\">Price Position</th>
          <th data-sortable=\"true\" data-column=\"15\">Today Change %</th>
          <th data-sortable=\"true\" data-column=\"16\">Vol MA 15</th>
          <th data-sortable=\"true\" data-column=\"17\">Vol MA 5</th>
        </tr>
      </thead>
      <tbody>
        {''.join(body_rows)}
      </tbody>
    </table>
    </div>
  </div>
  <script>
    const table = document.getElementById('optionTable');
    const filter = document.getElementById('expiryFilter');
    const headers = table.querySelectorAll('th[data-sortable="true"]');
    let sortState = {{ column: 9, direction: 'desc' }};

    function getCellValue(row, columnIndex) {{
      const cell = row.cells[columnIndex];
      return cell?.dataset.value ?? cell?.textContent.trim() ?? '';
    }}

    function parseValue(value) {{
      const numeric = parseFloat(value);
      return Number.isFinite(numeric) ? numeric : value.toLowerCase();
    }}

    function sortTable(columnIndex, direction) {{
      const rows = Array.from(table.querySelectorAll('tbody tr'));
      rows.sort((a, b) => {{
        const aValue = parseValue(getCellValue(a, columnIndex));
        const bValue = parseValue(getCellValue(b, columnIndex));
        if (typeof aValue === 'number' && typeof bValue === 'number') {{
          return direction === 'asc' ? aValue - bValue : bValue - aValue;
        }}
        return direction === 'asc' ? String(aValue).localeCompare(String(bValue)) : String(bValue).localeCompare(String(aValue));
      }});
      const tbody = table.querySelector('tbody');
      tbody.innerHTML = '';
      rows.forEach((row) => tbody.appendChild(row));
    }}

    function applyFilter() {{
      const value = filter.value;
      const rows = table.querySelectorAll('tbody tr');
      rows.forEach((row) => {{
        const match = !value || row.dataset.expiry === value;
        row.style.display = match ? '' : 'none';
      }});
    }}

    headers.forEach((header) => {{
      header.addEventListener('click', () => {{
        const columnIndex = Number(header.dataset.column);
        const direction = sortState.column === columnIndex && sortState.direction === 'asc' ? 'desc' : 'asc';
        sortState = {{ column: columnIndex, direction }};
        sortTable(columnIndex, direction);
      }});
    }});

    filter.addEventListener('change', applyFilter);
    sortTable(sortState.column, sortState.direction);
    applyFilter();
  </script>
</body>
</html>"""

