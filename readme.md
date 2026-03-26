Ingredient Safety Auditor

An AI-powered agentic workflow that audits cosmetic products for chemical purity. 
Built to bridge the gap between complex ingredient lists and consumer safety.

### Key Features
- **Dual-Mode Analysis:** Scrapes ingredients via URLs or accepts manual text paste to bypass bot-protections.
- **Agentic Logic:** Uses LangChain ReAct agents to autonomously fetch and analyze web data.
- **Purity Scoring:** Generates a structured 'Safety Score' (1-100) using Pydantic models.
- **Satva Pure Standards:** Flags harsh surfactants (SLES/SLS) and synthetic preservatives.

### Tech Stack
- **LLM:** Groq (Llama 3.3-70b)
- **Framework:** LangChain, Streamlit
- **Data Extraction:** BeautifulSoup4, Requests