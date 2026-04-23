import io
import re
from datetime import datetime

import pandas as pd
import streamlit as st


st.set_page_config(page_title="Excel Report Builder", layout="wide")

st.title("Excel → HTML Report")
st.caption("Browser-only report generator with stlite")

st.markdown(
    """
Upload an Excel workbook, select a sheet, review the extracted information,
and download an HTML report.
"""
)

uploaded_file = st.file_uploader(
    "Upload Excel file",
    type=["xlsx", "xlsm", "xls"],
)

def safe_filename(name: str) -> str:
    name = re.sub(r"[^\w\-\.]+", "_", name.strip())
    return name or "report"

def build_html_report(
    report_title: str,
    workbook_name: str,
    selected_sheet: str,
    sheet_names: list[str],
    df: pd.DataFrame,
    preview_rows: int,
) -> str:
    generated_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    preview_df = df.head(preview_rows).copy()

    column_list_html = "".join(
        f"<li><code>{str(col)}</code></li>" for col in df.columns
    )

    sheet_list_html = "".join(
        f"<li>{sheet}</li>" for sheet in sheet_names
    )

    preview_table_html = preview_df.to_html(
        index=False,
        border=0,
        classes="data-table",
        justify="left",
        escape=True,
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{report_title}</title>
  <style>
    :root {{
      --bg: #ffffff;
      --text: #1f2937;
      --muted: #6b7280;
      --border: #d1d5db;
      --accent: #2563eb;
      --card: #f9fafb;
    }}
    * {{
      box-sizing: border-box;
    }}
    body {{
      margin: 0;
      padding: 0;
      font-family: Arial, Helvetica, sans-serif;
      color: var(--text);
      background: var(--bg);
      line-height: 1.5;
    }}
    .page {{
      max-width: 1100px;
      margin: 0 auto;
      padding: 32px;
    }}
    h1 {{
      margin: 0 0 8px 0;
      font-size: 30px;
    }}
    .subtitle {{
      color: var(--muted);
      margin-bottom: 24px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 16px;
      margin: 24px 0 32px 0;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
    }}
    .card h2 {{
      font-size: 14px;
      margin: 0 0 8px 0;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .big {{
      font-size: 28px;
      font-weight: bold;
      color: var(--accent);
    }}
    section {{
      margin-top: 28px;
    }}
    section h2 {{
      font-size: 20px;
      margin-bottom: 12px;
      border-bottom: 2px solid var(--border);
      padding-bottom: 6px;
    }}
    ul {{
      margin: 0;
      padding-left: 20px;
    }}
    .data-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    .data-table th,
    .data-table td {{
      border: 1px solid var(--border);
      padding: 8px 10px;
      text-align: left;
      vertical-align: top;
    }}
    .data-table th {{
      background: #eef2ff;
    }}
    .footer {{
      margin-top: 32px;
      color: var(--muted);
      font-size: 12px;
      border-top: 1px solid var(--border);
      padding-top: 12px;
    }}
    @media print {{
      .page {{
        max-width: none;
        padding: 0;
      }}
      a {{
        color: inherit;
        text-decoration: none;
      }}
    }}
  </style>
</head>
<body>
  <div class="page">
    <h1>{report_title}</h1>
    <div class="subtitle">
      Workbook: <strong>{workbook_name}</strong> · Selected sheet: <strong>{selected_sheet}</strong>
    </div>

    <div class="grid">
      <div class="card">
        <h2>Rows</h2>
        <div class="big">{len(df):,}</div>
      </div>
      <div class="card">
        <h2>Columns</h2>
        <div class="big">{len(df.columns):,}</div>
      </div>
      <div class="card">
        <h2>Generated</h2>
        <div>{generated_at}</div>
      </div>
    </div>

    <section>
      <h2>Workbook Overview</h2>
      <p><strong>Available sheets:</strong></p>
      <ul>
        {sheet_list_html}
      </ul>
    </section>

    <section>
      <h2>Selected Sheet Details</h2>
      <p><strong>Sheet name:</strong> {selected_sheet}</p>
      <p><strong>Shape:</strong> {df.shape[0]} rows × {df.shape[1]} columns</p>
    </section>

    <section>
      <h2>Columns</h2>
      <ul>
        {column_list_html}
      </ul>
    </section>

    <section>
      <h2>Preview (first {preview_rows} rows)</h2>
      {preview_table_html}
    </section>

    <div class="footer">
      Generated locally in the browser.
    </div>
  </div>
</body>
</html>
"""


if uploaded_file is not None:
    file_bytes = uploaded_file.getvalue()

    try:
        excel_file = pd.ExcelFile(io.BytesIO(file_bytes))
    except Exception as exc:
        st.error("Could not open the Excel file.")
        st.exception(exc)
        st.stop()

    sheet_names = excel_file.sheet_names
    if not sheet_names:
        st.error("The workbook does not contain any sheets.")
        st.stop()

    col_left, col_right = st.columns([2, 1])

    with col_left:
        selected_sheet = st.selectbox("Select sheet", sheet_names)

    with col_right:
        preview_rows = st.slider("Preview rows", min_value=5, max_value=50, value=10, step=5)

    report_title_default = f"Report for {uploaded_file.name}"
    report_title = st.text_input("Report title", value=report_title_default)

    try:
        df = excel_file.parse(selected_sheet)
    except Exception as exc:
        st.error("Could not read the selected sheet.")
        st.exception(exc)
        st.stop()

    st.subheader("Extracted information")
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", f"{len(df):,}")
    c2.metric("Columns", f"{len(df.columns):,}")
    c3.metric("Sheets in workbook", f"{len(sheet_names):,}")

    with st.expander("Column names", expanded=True):
        st.write(list(map(str, df.columns)))

    with st.expander("Preview data", expanded=True):
        st.dataframe(df.head(preview_rows), use_container_width=True)

    html_report = build_html_report(
        report_title=report_title,
        workbook_name=uploaded_file.name,
        selected_sheet=selected_sheet,
        sheet_names=sheet_names,
        df=df,
        preview_rows=preview_rows,
    )

    st.subheader("Download")
    st.download_button(
        label="Download HTML report",
        data=html_report.encode("utf-8"),
        file_name=f"{safe_filename(report_title)}.html",
        mime="text/html",
    )

    st.info(
        "Tip: Open the downloaded HTML file in a browser and use Print / Save as PDF if you need a PDF."
    )

else:
    st.info("Upload an Excel file to get started.")