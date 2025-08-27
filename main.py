import streamlit as st
from sql import sql_chain

from router import router
from faq import ingest_faq_data,faq_chain

import chromadb


from chromadb.utils import embedding_functions
from pathlib import Path
from groq import Groq
import os
# Add e-commerce style background image
st.markdown(
    """
    <style>
        .stApp {
            background-image: url("https://img.freepik.com/free-photo/shopping-cart-smartphone-online-shopping-banner_23-2148574417.jpg"); 
            background-attachment: fixed;
            background-size: cover;
            background-repeat: no-repeat;
        }

        .stApp::before {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.4); /* dark overlay for contrast */
            z-index: 0;
        }

        .stApp > div {
            position: relative;
            z-index: 1;
        }

        .stMarkdown, .stTextInput, .stChatMessage, .stSubheader, .stTitle {
            color: Black !important;
        }

        section[data-testid="stSidebar"] {
            color: black !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)





faq_path=Path(__file__).parent/"resource/faq_data.csv"
print(faq_path)

ingest_faq_data(faq_path)





st.title("E-commerce Chatbot")


def ask(query):

    route=router(query).name

    if query=="hi":
        return "welcome how can I help you?"
    elif route=='faq':

        answer=faq_chain(query)

        return answer

    elif route=='sql':
        return sql_chain(query)
    else:
        return f"Route {route} in not implemented yet"



query=st.chat_input("Write a query")


if "messages" not in st.session_state:
    st.session_state["messages"]=[]

for message in st.session_state["messages"]:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

if query:
    with st.chat_message("user"):
        st.markdown(query)
    st.session_state.messages.append({"role":"user","content":query})

    response=ask(query)
    with st.chat_message("assistant"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content":response})