import streamlit as st
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows
from io import BytesIO

# ---- Calculation Function ----
def calculate_kb(girth_ft, girth_in, length_ft, length_in):
    girth_total_in = girth_ft * 12 + girth_in
    length_total_ft = length_ft + (length_in / 12)
    kb = (girth_total_in ** 2 * length_total_ft) / 2304
    return round(kb, 2)

# ---- PAGE CONFIG ----
st.set_page_config(page_title="Wood KB Calculator", page_icon="🌲", layout="centered")

# ---- CUSTOM CSS ----
st.markdown("""
    <style>
        body { background-color: #f4efe6; }
        .main { background-color: #fff8f0; border-radius: 15px; padding: 12px; }
        h1 { text-align: center; color: #3e2723; font-size: 28px; font-weight: bold; margin-top: 6px; }
        .stButton>button, .stDownloadButton>button { 
            width: 100%; padding: 12px; font-size: 17px; border-radius: 12px;
            background-color: #6d4c41; color: white; font-weight: 600;
        }
        .stButton>button:hover, .stDownloadButton>button:hover { background-color: #8d6e63; }
        .totals-box { 
            background-color: #d7ccc8; padding: 12px; border-radius: 12px; 
            margin-top: 10px; font-weight: bold; font-size: 16px; color: #3e2723;
        }
        .amount-box { 
            background-color: #fff3e0; padding: 12px; border-radius: 12px;
            margin-top: 10px; font-weight: bold; font-size: 16px; color: #e65100;
        }
        .footer { text-align: center; margin-top: 28px; color: #6d4c41; font-size: 12px; font-style: italic; }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1>🌲 Round Wood KB Calculator</h1>", unsafe_allow_html=True)

# ---- Session State ----
if "logs" not in st.session_state:
    st.session_state.logs = []

# ---- Input Form ----
st.markdown("### ➕ Enter New Wood Piece")
with st.container():
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        girth_ft = st.number_input("Girth (Feet)", min_value=0, step=1, value=5, key="gft")
    with c2:
        girth_in = st.number_input("Girth (Inches)", min_value=0, max_value=11, step=1, value=0, key="gin")
    with c3:
        length_ft = st.number_input("Length (Feet)", min_value=0, step=1, value=10, key="lft")
    with c4:
        length_in = st.number_input("Length (Inches)", min_value=0, max_value=11, step=1, value=0, key="lin")

    category = st.selectbox("Category", ["Maal", "Packing"], key="cat")

# ---- Add Piece ----
if st.button("➕ Add Piece", use_container_width=True):
    kb_value = calculate_kb(girth_ft, girth_in, length_ft, length_in)
    st.session_state.logs.append({
        "Category": category,
        "Girth": f"{girth_ft}ft {girth_in}in",
        "Length": f"{length_ft}ft {length_in}in",
        "KB": round(kb_value, 2)
    })
    st.success(f"✅ Added {category} piece → {kb_value:.2f} KB")

# ---- Show Logs ----
if st.session_state.logs:
    df = pd.DataFrame(st.session_state.logs)
    st.markdown("### 🪵 All Wood Pieces")

    for i, row in df.iterrows():
        c1, c2, c3, c4, c5, c6 = st.columns([1, 2, 2, 2, 2, 1])
        c1.write(i + 1)
        c2.write(row["Category"])
        c3.write(row["Girth"])
        c4.write(row["Length"])
        c5.write(f"{row['KB']:.2f} KB")
        if c6.button("❌", key=f"del_{i}"):
            st.session_state.logs.pop(i)
            st.rerun()

    # Totals
    total_maal_kb = df[df["Category"] == "Maal"]["KB"].sum()
    total_packing_kb = df[df["Category"] == "Packing"]["KB"].sum()
    grand_total_kb = total_maal_kb + total_packing_kb

    total_maal_pieces = df[df["Category"] == "Maal"].shape[0]
    total_packing_pieces = df[df["Category"] == "Packing"].shape[0]
    total_pieces = len(df)

    # Totals Output
    st.markdown(f"<div class='totals-box'>🌳 Total Maal: {total_maal_kb:.2f} KB — Pieces: {total_maal_pieces}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='totals-box'>📦 Total Packing: {total_packing_kb:.2f} KB — Pieces: {total_packing_pieces}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='totals-box'><b>🔢 Grand Total: {grand_total_kb:.2f} KB — Total Pieces: {total_pieces}</b></div>", unsafe_allow_html=True)

    # Optional Rates
    with st.expander("💰 Enter Rates (₹ per KB) — Optional"):
        maal_rate = st.number_input("Rate for Maal (₹ / KB)", min_value=0, step=1, format="%d", key="maal_rate")
        packing_rate = st.number_input("Rate for Packing (₹ / KB)", min_value=0, step=1, format="%d", key="packing_rate")

    if maal_rate > 0 or packing_rate > 0:
        df_download = df.copy()
        df_download["Rate (₹/KB)"] = df_download["Category"].map({"Maal": maal_rate, "Packing": packing_rate})
        df_download["Amount (₹)"] = (df_download["KB"] * df_download["Rate (₹/KB)"]).round(0).astype(int)

        total_maal_amount = int(total_maal_kb * maal_rate)
        total_packing_amount = int(total_packing_kb * packing_rate)
        grand_total_amount = total_maal_amount + total_packing_amount

        st.markdown(f"<div class='amount-box'>🌳 Maal Amount = ₹ {total_maal_amount:,}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='amount-box'>📦 Packing Amount = ₹ {total_packing_amount:,}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='amount-box'><b>💰 Grand Total Amount = ₹ {grand_total_amount:,}</b></div>", unsafe_allow_html=True)
    else:
        df_download = df.copy()
        total_maal_amount = total_packing_amount = grand_total_amount = None

    # ---- Excel Export ----
    def to_excel_styled(df_export):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Wood Logs"

        for r in dataframe_to_rows(df_export, index=False, header=True):
            ws.append(r)

        header_fill = PatternFill("solid", fgColor="6d4c41")
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = header_fill

        ws.append([])  # empty row before totals

        ws.append(["TOTAL MAAL", "", "", f"{total_maal_kb:.2f} KB", f"{total_maal_pieces} pieces"])
        ws.append(["TOTAL PACKING", "", "", f"{total_packing_kb:.2f} KB", f"{total_packing_pieces} pieces"])
        ws.append(["GRAND TOTAL", "", "", f"{grand_total_kb:.2f} KB", f"{total_pieces} pieces"])

        if total_maal_amount is not None:
            ws.append([])
            ws.append(["MAAL AMOUNT", "", "", f"₹ {total_maal_amount:,}"])
            ws.append(["PACKING AMOUNT", "", "", f"₹ {total_packing_amount:,}"])
            ws.append(["GRAND TOTAL AMOUNT", "", "", f"₹ {grand_total_amount:,}"])

        last_rows = 6 if total_maal_amount is not None else 3
        for row in range(ws.max_row - last_rows + 1, ws.max_row + 1):
            for cell in ws[row]:
                cell.font = Font(bold=True)

        stream = BytesIO()
        wb.save(stream)
        return stream.getvalue()

    # ---- Downloads ----
    st.download_button(
        label="📥 Download as CSV",
        data=df_download.to_csv(index=False, float_format="%.2f").encode("utf-8"),
        file_name="wood_logs.csv",
        mime="text/csv",
    )

    st.download_button(
        label="📊 Download as Excel",
        data=to_excel_styled(df_download),
        file_name="wood_logs.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    # ---- Clear All ----
    if st.button("🗑️ Clear All", use_container_width=True):
        st.session_state.logs = []
        st.warning("All entries cleared!")

# ---- Footer ----
st.markdown("<div class='footer'>Made by Laxmi Kant Sharma 🪵 | For Personal Use Only</div>", unsafe_allow_html=True)

