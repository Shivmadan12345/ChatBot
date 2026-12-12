# a simple qna chatbot using langchain and groq

import streamlit as st
from langchain.chat_models import init_chat_model
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(page_title="Simple langchain chatbot with groq", page_icon="🤖")

st.title("Simple langchain chat with groq")
st.markdown("learn langchain basics with groq")

with st.sidebar:
    st.header("Settings")
    # api_key = st.text_input("GROQ API Key", type="password", help="Get your API key from https://groq.com")
    api_key = os.getenv("GROQ_API_KEY")
    model_name = st.selectbox(
        "Model",
        ["llama-3.1-8b-instant", "meta-llama/llama-4-scout-17b-16e-instruct"],
        index=0
    )
    if(st.button ("Clear Chat")):
        st.session_state.messages = []
        st.rerun()

#initalize the session
if "messages" not in st.session_state:
    st.session_state.messages = []

#initlaize the chat model
@st.cache_resource
def get_chain(api_key, model_name):
    if not api_key:
        return None
    #intialize
    llm = ChatGroq(groq_api_key=api_key, 
                   model=model_name, 
                   temperature=0.7, 
                   streaming=True)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "you are a helpful assistant powered by groq. answer the quesitons clearly and consisely. if you don't know the answer, say 'I don't know'"),
        ("human", "{question}"),
    ])

    chain = prompt | llm | StrOutputParser()

    return chain

chain = get_chain(api_key, model_name)

if not chain:
    st.warning("Please enter your GROQ API key in the sidebar to start chatting.")
    st.markdown("Get your API key from [Groq](https://groq.com) and enter it in the sidebar.")

else:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    if question := st.chat_input("Ask me anything"):
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        #generate response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""

            try:
                for chunk in chain.stream({"question": question}):
                    full_response += chunk
                    message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)
                
                    # add to history
                st.session_state.messages.append({"role" : "assistant", "content": full_response})
            except Exception as e: 
                st.error(f"error: {str(e)}")

st.markdown("---")
st.markdown("### try these examples")
col1, col2 = st.columns(2)
with col1:
    st.markdown("**What is langchain?**")
    st.markdown("explain groq LPU technology")
with col2:
    st.markdown("How do i learn programming")
    st.markdown("write a haiku about it")

st.markdown("***")
st.markdown("build with langchain & groq | experience the speed")