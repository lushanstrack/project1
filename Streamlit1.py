import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# -----------------------------
# AUTO REFRESH
# -----------------------------
st_autorefresh(interval=5000, key="refresh")

# -----------------------------
# LOAD EXCEL
# -----------------------------
EXCEL_FILE = "matches.xlsx"

df = pd.read_excel(EXCEL_FILE)

st.title("Rivalry Scoreboard")

# -----------------------------
# FILTER
# -----------------------------
games = ["All"] + sorted(df["Game"].dropna().unique().tolist())

selected_game = st.selectbox(
    "Filter by Game",
    games
)

# -----------------------------
# APPLY FILTER
# -----------------------------
if selected_game != "All":
    filtered_df = df[df["Game"] == selected_game]
else:
    filtered_df = df

# -----------------------------
# TOTAL SCORES
# -----------------------------
START_SEL = 47
START_KIANA = 21

sel_wins = (
    (filtered_df["Winner"] == "Sel").sum()
    + START_SEL
)

kiana_wins = (
    (filtered_df["Winner"] == "Kiana").sum()
    
    + START_KIANA
)

col1, col2 = st.columns(2)

with col1:
    st.metric("Sel", sel_wins)

with col2:
    st.metric("Kiana", kiana_wins)

# -----------------------------
# ADD MATCH FORM
# -----------------------------
st.divider()
st.subheader("Add Match")

with st.form("match_form"):

    game = st.selectbox(
        "Game",
        [
            "Mortal Kombat",
            "Pockemon TCG",
            "LoL Araam",
            "Wild Rift",
            "Fifa",
        ]
    )

    winner = st.selectbox(
        "Winner",
        ["Sel", "Kiana"]
    )

    notes = st.text_input("Notes")

    submitted = st.form_submit_button("Add Match")

    if submitted:

        loser = "Kiana" if winner == "Sel" else "Sel"

        new_row = {
            "Date": datetime.now(),
            "Game": game,
            "Winner": winner,
            "Loser": loser,
            "Notes": notes
        }

        # ADD ROW
        df = pd.concat(
            [df, pd.DataFrame([new_row])],
            ignore_index=True
        )

        # SAVE BACK TO EXCEL
        df.to_excel(EXCEL_FILE, index=False)

        st.success("Match Added!")

# -----------------------------
# MATCH HISTORY
# -----------------------------
st.divider()
st.subheader("Recent Matches")

st.dataframe(
    filtered_df.sort_values(
        "Date",
        ascending=False
    ).head(10)
)

# -----------------------------
# PROGRESS CHART
# -----------------------------
if not filtered_df.empty:

    chart_df = filtered_df.sort_values("Date").copy()

    chart_df["SelPoint"] = (
        chart_df["Winner"] == "Sel"
    ).astype(int)

    chart_df["KianaPoint"] = (
        chart_df["Winner"] == "Kiana"
    ).astype(int)

    chart_df["Sel Total"] = (
        chart_df["SelPoint"].cumsum()
    )

    chart_df["Kiana Total"] = (
        chart_df["KianaPoint"].cumsum()
    )

    st.subheader("Progress Over Time")

    st.line_chart(
        chart_df.set_index("Date")[
            ["Sel Total", "Kiana Total"]
        ]
    )
