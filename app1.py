# Line 1: Imports
import os
import requests
import certifi
import urllib3
import streamlit as st
from dotenv import load_dotenv
from typing import List, Union, Any
from pydantic import BaseModel, Field
from bs4 import BeautifulSoup
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain.agents import create_agent

# Line 15: Setup
load_dotenv(override=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Line 19: Data Model (Defined once at the top)
class ShampooAudit(BaseModel):
    name: str = Field(description="Name of the shampoo")
    ingredients: Union[List[str], str] = Field(description="List of ingredients found")
    safety_score: Union[int, str, Any] = Field(description="Score from 1-100 based on natural purity")
    verdict: str = Field(description="Final recommendation for customers")

# Line 26: Tools
@tool
def scrape_webpage(url: str):
    """Fetches HTML content and returns a clean string of text."""
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'}
    try:
        response = requests.get(url, headers=headers, timeout=15, verify=False)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        for script in soup(["script", "style"]):
            script.extract()
        return soup.get_text(separator=' ', strip=True)[:4000]
    except Exception as e:
        return f"An error occurred: {e}"

# Line 41: Sidebar Settings
with st.sidebar:
    st.header("Settings")
    groq_api_key = st.text_input("Groq API Key", type="password")
    st.info("Get your key at console.groq.com")

# Line 47: UI Layout
st.title("🌿 Satva Pure Ingredient Auditor")
st.markdown("### 🔍 Option 1: URL Analysis")
col1, col2 = st.columns(2)
with col1:
    url1 = st.text_input("Shampoo URL 1")
with col2:
    url2 = st.text_input("Shampoo URL 2")

st.markdown("### ✍️ Option 2: Manual Ingredient Paste")
manual1 = st.text_area("Paste Ingredients for Shampoo 1:", height=100)
manual2 = st.text_area("Paste Ingredients for Shampoo 2:", height=100)

# Line 60: Main Logic
if st.button("Analyze & Compare"):
    if not groq_api_key:
        st.error("Please enter your Groq API Key.")
    else:
        # Check if we are using Manual or URL mode
        is_manual = bool(manual1.strip()) and bool(manual2.strip())
        
        with st.spinner("🔍 Satva Pure AI is auditing ingredients..."):
            try:
                # Initialize LLM
                llm = ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=groq_api_key, temperature=0)
                
                # --- CASE 1: MANUAL PASTE ---
                if is_manual:
                    query = f"""Compare these two shampoos based on the following ingredients:
                    Shampoo 1: {manual1}
                    Shampoo 2: {manual2}
                    Create a table with columns: [Ingredient, Function, Safety, Brand presence]."""
                    # Use standard invoke for manual text
                    final_output = llm.invoke(query).content
                
                # --- CASE 2: URL ANALYSIS ---
                elif url1.strip() and url2.strip():
                    # Define Agent for URLs
                    tools = [scrape_webpage]
                    agent = create_agent(model=llm, tools=tools, system_prompt="You are a Cosmetic Chemist. Use scrape_webpage only.")
                    
                    query = f"Compare these two shampoos for ingredients: {url1} and {url2}"
                    response = agent.invoke({"input": query})
                    
                    # Extract string from Agent response
                    if isinstance(response, dict) and "output" in response:
                        final_output = response["output"]
                    elif isinstance(response, dict) and "messages" in response:
                        final_output = response["messages"][-1].content
                    else:
                        final_output = str(response)
                else:
                    st.warning("Please provide two URLs or paste ingredients for both.")
                    st.stop()

                # Line 102: Output and Structured Scoring
                if "blocking access" in final_output.lower() and not is_manual:
                    st.warning("⚠️ Access Blocked. Please use the 'Manual Paste' option.")
                else:
                    st.success("Audit Complete!")
                    st.markdown("### Final Verdict:")
                    st.markdown(final_output)

                    # Get Purity Score
                    structured_llm = llm.with_structured_output(ShampooAudit)
                    data_summary = structured_llm.invoke(f"Summarize this report into the required schema: {final_output}")
                    
                    # Clean the score
                    try:
                        clean_score = int(float(data_summary.safety_score))
                    except:
                        clean_score = 50

                    st.divider()
                    st.metric("Purity Score", f"{clean_score}/100")
                    st.write(f"**Verdict:** {data_summary.verdict}")

            except Exception as e:
                st.error(f"An error occurred: {e}")