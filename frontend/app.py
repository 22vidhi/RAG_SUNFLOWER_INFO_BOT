import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/ask"

st.set_page_config(page_title="RAGBOT")
st.title("RAG-SUNFLOWER-INFO-Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask something..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            response = requests.post(API_URL, json={"question": prompt}, timeout=180)
            if response.ok:
                answer = response.json().get("answer", "No answer returned.")
            else:
                answer = f"API error {response.status_code}: {response.text}"
        except requests.RequestException as exc:
            answer = f"Failed to connect to backend API: {exc}"

        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
