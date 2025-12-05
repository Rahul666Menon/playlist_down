import streamlit as st
import requests
import time

st.set_page_config(page_title="Spotify Downloader", layout="centered")

st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        margin-top: 20px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("Spotify Downloader")

API_URL = "http://127.0.0.1:8000"

if "task_id" not in st.session_state:
    st.session_state.task_id = None

url_input = st.text_input("Playlist URL", placeholder="https://open.spotify.com/playlist/...")

if st.button("Start Download"):
    if url_input:
        try:
            resp = requests.post(f"{API_URL}/download", json={"url": url_input})
            if resp.status_code == 200:
                st.session_state.task_id = resp.json()["task_id"]
            else:
                st.error("Failed to start download")
        except requests.exceptions.ConnectionError:
            st.error("Backend is not running")
    else:
        st.warning("Please enter a URL")

if st.session_state.task_id:
    progress_bar = st.progress(0)
    status_text = st.empty()

    while True:
        try:
            status_resp = requests.get(f"{API_URL}/status/{st.session_state.task_id}")
            if status_resp.status_code != 200:
                break

            data = status_resp.json()
            status = data["status"]

            if status == "queued":
                status_text.text("Queued...")

            elif status == "fetching_metadata":
                status_text.text("Fetching playlist info...")

            elif status == "downloading":
                total = data["total"]
                progress = data["progress"]
                current = data["current_song"]

                if total > 0:
                    pct = int((progress / total) * 100)
                    progress_bar.progress(pct)

                status_text.text(f"Downloading: {current} ({progress}/{total})")

            elif status == "zipping":
                progress_bar.progress(100)
                status_text.text("Creating Zip file...")

            elif status == "completed":
                progress_bar.progress(100)
                status_text.success("Done!")
                st.link_button("Download ZIP", data["download_url"])
                st.session_state.task_id = None
                break

            elif status == "failed":
                error_msg = data.get("error", "Unknown Error")
                status_text.error(f"Process failed: {error_msg}")
                st.session_state.task_id = None
                break

            time.sleep(1)

        except Exception as e:
            st.error(f"Frontend Error: {e}")
            break
