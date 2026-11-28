"""
AQUAGUARD X - Login & User Authentication Page
Handles session management, role verification, and quick-login demonstration credentials.
"""

import streamlit as st
from backend.database import authenticate_user, register_user, log_audit

def render():
    st.markdown("""
    <div style="text-align: center; margin-bottom: 30px;">
        <h1 style="color: #00E5FF; font-size: 2.6rem; margin-bottom: 4px; letter-spacing: -0.5px;">AQUAGUARD X</h1>
        <p style="color: #80DEEA; font-size: 1.05rem;">Autonomous Industrial Water Leakage Intelligence Platform</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        tab_login, tab_register, tab_demo = st.tabs(["🔐 Sign In", "📝 Register Operator", "⚡ Quick Demo Access"])

        with tab_login:
            st.markdown("##### Authorized Platform Access")
            username = st.text_input("Username", key="login_user")
            password = st.text_input("Password", type="password", key="login_pass")

            if st.button("Authenticate", use_container_width=True):
                user = authenticate_user(username, password)
                if user:
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = user
                    log_audit(user["username"], "LOGIN", "Successful interactive authentication.")
                    st.success(f"Welcome back, {user['full_name']}!")
                    st.rerun()
                else:
                    st.error("Invalid credentials. Try again or use Quick Demo Access.")

        with tab_register:
            st.markdown("##### Register New Campus Operator")
            reg_name = st.text_input("Full Name", key="reg_name")
            reg_user = st.text_input("Username", key="reg_user")
            reg_pass = st.text_input("Password", type="password", key="reg_pass")
            reg_role = st.selectbox("Role", ["operator", "analyst", "admin"], key="reg_role")

            if st.button("Create Account", use_container_width=True):
                if reg_name and reg_user and reg_pass:
                    ok, msg = register_user(reg_user, reg_pass, reg_name, reg_role)
                    if ok:
                        st.success(msg + " You can now sign in.")
                    else:
                        st.error(msg)
                else:
                    st.warning("Please fill out all registration fields.")

        with tab_demo:
            st.markdown("##### Instant Hackathon Demonstration Credentials")
            st.caption("Click any profile below to bypass credential entry during live evaluation.")

            demo_cols = st.columns(3)
            with demo_cols[0]:
                if st.button("👑 Admin", use_container_width=True):
                    user = authenticate_user("admin", "aquaguard2026")
                    if user:
                        st.session_state["authenticated"] = True
                        st.session_state["user"] = user
                        st.rerun()
            with demo_cols[1]:
                if st.button("🛠️ Operator", use_container_width=True):
                    user = authenticate_user("operator", "waterop123")
                    if user:
                        st.session_state["authenticated"] = True
                        st.session_state["user"] = user
                        st.rerun()
            with demo_cols[2]:
                if st.button("📈 Analyst", use_container_width=True):
                    user = authenticate_user("analyst", "analyst123")
                    if user:
                        st.session_state["authenticated"] = True
                        st.session_state["user"] = user
                        st.rerun()

