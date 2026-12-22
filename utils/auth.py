import streamlit as st
import hashlib, time
from utils.storage import load_users, save_users


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_session():
    for key, default in [("logged_in", False), ("user", None), ("user_id", None)]:
        if key not in st.session_state:
            st.session_state[key] = default


def login_user(email: str, password: str):
    users = load_users()
    for uid, u in users.items():
        if u["email"] == email and u["password"] == _hash(password):
            st.session_state["logged_in"] = True
            st.session_state["user_id"]   = uid
            st.session_state["user"]      = u
            return True, "OK"
    return False, "Invalid email or password."


def register_user(name: str, email: str, grade: str, password: str):
    if not all([name, email, grade, password]):
        return False, "All fields are required."
    users = load_users()
    if any(u["email"] == email for u in users.values()):
        return False, "Email already registered."
    uid = f"u_{int(time.time())}"
    from datetime import date
    users[uid] = {
        "id": uid,
        "name": name,
        "email": email,
        "grade": grade,
        "password": _hash(password),
        "joined": date.today().strftime("%d %b %Y"),
        "history": []
    }
    save_users(users)
    st.session_state["logged_in"] = True
    st.session_state["user_id"]   = uid
    st.session_state["user"]      = users[uid]
    return True, "OK"


def logout_user():
    st.session_state["logged_in"] = False
    st.session_state["user"]      = None
    st.session_state["user_id"]   = None


def save_current_user(updated_user: dict):
    """Persist changes to the current user back to disk and session."""
    users = load_users()
    uid = st.session_state["user_id"]
    users[uid] = updated_user
    save_users(users)
    st.session_state["user"] = updated_user
