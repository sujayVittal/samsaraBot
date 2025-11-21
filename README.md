# Samsara Customer Stories RAG Chatbot

A RAG (Retrieval-Augmented Generation) chatbot that answers questions about Samsara's customers using their success stories. This project demonstrates an advanced "Knowledge Layer" architecture for efficient, scalable context management.

## 🚀 Features

- **Live Web Scraping**: Extracts customer stories directly from [samsara.com/customers](https://www.samsara.com/customers).
- **Advanced RAG**: Uses OpenAI embeddings and vector search to retrieve relevant story chunks.
- **Knowledge Layer Architecture**: 
  - **O(1) Context Retrieval**: Extracts domain patterns (ROI, industries) once at startup.
  - **Prompt Skills**: Modular plugins (Sales Focus, Technical Detail, etc.) that activate based on query intent.
  - **Dynamic Prompting**: Constructs lean, targeted prompts to minimize token usage and latency.
- **Interactive UI**: Streamlit-based chat interface with an "Architecture Showcase" mode.

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/samsara-rag-chatbot.git
   cd samsara-rag-chatbot
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 🏃‍♂️ Usage

1. **Run the Streamlit app:**
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Initialize the Chatbot:**
   - Enter your OpenAI API key in the sidebar.
   - Click **"Initialize Chatbot"**.
   - The app will scrape the latest stories, build the knowledge layer, and create the vector index.

3. **Chat & Explore:**
   - Ask questions like:
     - *"What is the ROI for logistics companies?"*
     - *"How does the camera implementation work?"*
     - *"Summarize the benefits for construction customers."*
   - Click **"Explain Architecture"** in the sidebar to see a comparison of this approach vs. traditional RAG.
   - Expand the **"🧠 Architecture Showcase"** in the chat to see the active skills and dynamic prompt for each response.

## 📂 Project Structure

- `samsara_scraper.py`: Web scraper for extracting customer stories.
- `knowledge_layer.py`: **Core Innovation**. Handles domain knowledge extraction and prompt skills.
- `rag_chatbot.py`: RAG engine integrating the Knowledge Layer.
- `streamlit_app.py`: Chat interface with architecture visualization.
- `requirements.txt`: Project dependencies.

## 🔧 Technical Details

- **Embedding Model**: `text-embedding-3-small`
- **LLM**: `gpt-3.5-turbo` (Optimized for speed & cost)
- **Chunking**: 150 words, 40 word overlap
- **Retrieval**: Top 5 chunks, 0.3 similarity threshold
- **Response Time**: ~3 seconds per query

## 📄 License

MIT

