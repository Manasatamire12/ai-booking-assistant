import streamlit as st
import pandas as pd

from utils.db import get_all_bookings, search_bookings


def admin_page():
    st.title("Admin Dashboard - Bookings")

    st.info("Default admin password is `admin123`. Change in code for production.")
    if "is_admin" not in st.session_state:
        st.session_state.is_admin = False

    if not st.session_state.is_admin:
        pwd = st.text_input("Enter admin password", type="password")
        if st.button("Login"):
            if pwd == "admin123":
                st.session_state.is_admin = True
                st.success("Logged in as admin.")
            else:
                st.error("Wrong password.")
        return

    tab1, tab2 = st.tabs(["All bookings", "Search"])

    with tab1:
        bookings = get_all_bookings()
        if not bookings:
            st.write("No bookings yet.")
        else:
            df = pd.DataFrame(bookings)
            st.dataframe(df, use_container_width=True)
            st.download_button(
                "Download CSV",
                data=df.to_csv(index=False),
                file_name="bookings.csv",
                mime="text/csv",
            )

    with tab2:
        term = st.text_input("Search by name or email")
        if st.button("Search") and term.strip():
            results = search_bookings(term.strip())
            if not results:
                st.write("No matching bookings.")
            else:
                df = pd.DataFrame(results)
                st.dataframe(df, use_container_width=True)
