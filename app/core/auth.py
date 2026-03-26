import streamlit as st

def login():
    st.sidebar.markdown("### 🔐 Login")

    password = st.sidebar.text_input("Contraseña", type="password")

    if password == "admin123":  # luego lo mejoramos
        st.session_state.admin = True
    else:
        st.session_state.admin = False