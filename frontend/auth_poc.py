import html
import os
from urllib.parse import urljoin

import httpx
import streamlit as st
import streamlit.components.v1 as components

API_URL = os.environ.get("CAREERLENS_AUTH_POC_API_URL", "http://127.0.0.1:8011").rstrip("/")
COOKIE_NAME = "career_poc_session"

st.set_page_config(page_title="CareerLens Auth PoC", page_icon="CL")
st.title("CareerLens AI — Authentication PoC")
st.caption("Isolated test only. This is not the production authentication system.")


def render_browser_auth_component() -> None:
    login_url = html.escape(urljoin(API_URL + "/", "login"), quote=True)
    logout_url = html.escape(urljoin(API_URL + "/", "logout"), quote=True)
    markup = f"""
    <!doctype html>
    <html>
      <head>
        <meta charset="utf-8">
        <style>
          body {{ font-family: sans-serif; margin: 0; color: #172b4d; }}
          form {{ display: grid; gap: 0.6rem; max-width: 24rem; }}
          input, button {{ box-sizing: border-box; padding: 0.65rem; }}
          button {{ cursor: pointer; }}
          #status {{ margin-top: 0.7rem; }}
        </style>
      </head>
      <body>
        <form id="login-form">
          <label>Test username <input id="username" autocomplete="username" required></label>
          <label>Test password <input id="password" type="password"
            autocomplete="current-password" required></label>
          <button type="submit">Log in</button>
        </form>
        <button id="logout-button" type="button">Log out</button>
        <p id="status" role="status" aria-live="polite"></p>
        <script>
          const loginUrl = "{login_url}";
          const logoutUrl = "{logout_url}";
          const status = document.getElementById("status");

          document.getElementById("login-form").addEventListener("submit", async (event) => {{
            event.preventDefault();
            status.textContent = "Signing in…";
            try {{
              const response = await fetch(loginUrl, {{
                method: "POST",
                credentials: "include",
                headers: {{ "Content-Type": "application/json" }},
                body: JSON.stringify({{
                  username: document.getElementById("username").value,
                  password: document.getElementById("password").value
                }})
              }});
              if (!response.ok) {{
                status.textContent = response.status === 401
                  ? "Invalid test credentials."
                  : "Login failed. Check the PoC API configuration.";
                return;
              }}
              document.getElementById("password").value = "";
              window.parent.location.reload();
            }} catch (error) {{
              status.textContent = "Could not reach the PoC API.";
            }}
          }});

          document.getElementById("logout-button").addEventListener("click", async () => {{
            status.textContent = "Signing out…";
            try {{
              await fetch(logoutUrl, {{ method: "POST", credentials: "include" }});
              window.parent.location.reload();
            }} catch (error) {{
              status.textContent = "Could not reach the PoC API.";
            }}
          }});
        </script>
      </body>
    </html>
    """
    components.html(markup, height=250, scrolling=False)


render_browser_auth_component()

session_token = st.context.cookies.get(COOKIE_NAME)
if not session_token:
    st.info("Not authenticated. Log in above to set the browser-managed session cookie.")
else:
    try:
        response = httpx.get(
            urljoin(API_URL + "/", "me"),
            cookies={COOKIE_NAME: session_token},
            timeout=5,
        )
    except httpx.HTTPError:
        st.error("Could not reach the PoC API.")
    else:
        if response.status_code == 200:
            st.success(f"Authenticated as {response.json()['username']}.")
        elif response.status_code == 401:
            st.warning("The session is missing, invalid, expired, or logged out.")
        else:
            st.error(f"PoC API returned HTTP {response.status_code}.")
