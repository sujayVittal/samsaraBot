import streamlit as st
from rag_chatbot import RAGChatbot
from samsara_scraper import SamsaraCustomerScraper
import os

st.set_page_config(
    page_title="Samsara Customer Stories Chatbot",
    page_icon="🚛",
    layout="wide"
)

# Initialize session state
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = None
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Title
st.title("🚛 Samsara Customer Stories Chatbot")
st.markdown("Ask questions about Samsara's customers based on their success stories.")

# Sidebar
with st.sidebar:
    st.header("Configuration")
    
    # API Key
    api_key = st.text_input("OpenAI API Key", type="password")
    
    # Initialize button
    if st.button("Initialize Chatbot"):
        if not api_key:
            st.error("Please enter your OpenAI API key")
        else:
            with st.spinner("Initializing..."):
                try:
                    # Scrape if needed
                    if not os.path.exists('customer_stories.json'):
                        st.info("Scraping customer stories...")
                        scraper = SamsaraCustomerScraper()
                        stories = scraper.scrape_all()
                        scraper.save(stories)
                    
                    # Build chatbot
                    chatbot = RAGChatbot(api_key)
                    chatbot.load_stories()
                    chatbot.chunk_stories()
                    chatbot.build_index()
                    
                    st.session_state.chatbot = chatbot
                    st.success("Ready!")
                except Exception as e:
                    st.error(f"Error: {e}")
    
    # Stats
    if st.session_state.chatbot:
        st.markdown("---")
        st.metric("Stories", len(st.session_state.chatbot.stories))
        st.metric("Chunks", len(st.session_state.chatbot.chunks))
        
        if st.button("Explain Architecture"):
            explanation = st.session_state.chatbot.explain_architecture()
            st.info("Check the main area for the architecture breakdown!")
            st.session_state.messages.append({
                "role": "assistant", 
                "content": f"""### 🏗️ Architecture Comparison

**Traditional Approach:**
{explanation['traditional_approach']['description']}
*Problems:*
{chr(10).join(['- ' + p for p in explanation['traditional_approach']['problems']])}

**Our Knowledge Layer Approach:**
{explanation['our_approach']['description']}
*Benefits:*
{chr(10).join(['- ' + b for b in explanation['our_approach']['benefits']])}"""
            })
            st.rerun()

# Chat interface
if st.session_state.chatbot:
    # Display messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about Samsara's customers..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.chatbot.chat(prompt)
                st.markdown(response)
        
        # Add to history
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        # Showcase the architecture
        if hasattr(st.session_state.chatbot, 'last_run_details') and st.session_state.chatbot.last_run_details:
            details = st.session_state.chatbot.last_run_details
            with st.expander("🧠 Architecture Showcase: Knowledge Layer & Prompt Skills", expanded=True):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**🎯 Active Prompt Skills**")
                    st.info("\n\n".join(details['active_skills']) if details['active_skills'] else "No specific skills triggered")
                with c2:
                    st.markdown("**📚 Knowledge Context**")
                    st.success(details['knowledge_context'] if details['knowledge_context'] else "No specific domain context needed")
                
                st.markdown("**🏗️ Constructed System Prompt**")
                st.code(details['system_prompt'], language="text")
else:
    st.info("👈 Enter your OpenAI API key and click 'Initialize Chatbot' to start")

st.markdown("---")
st.markdown("Built with Streamlit, OpenAI, and ❤️")
