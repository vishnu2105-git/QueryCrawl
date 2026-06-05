


# QueryCrawl 🕸️✨

**Intelligent Web Crawler & Action-Oriented Answer Agent**

QueryCrawl is an AI-powered web research assistant that completely reimagines how you search the web. Instead of just giving you a list of blue links, it uses large language models to understand your intent, intelligently select the best websites to scrape, dynamically extract structured data from those sites, and present it all in a beautiful, real-time streaming UI.

Whether you are looking for remote Python jobs, the best budget mechanical keyboards, or the latest AI conferences, QueryCrawl adapts its scraping schemas on the fly to get you exactly the data you need.

---

## 🚀 Features

*   **Dynamic Intent Recognition**: Understands exactly what you are looking for (Jobs, Products, News, Events, etc.) and adapts its behavior.
*   **Targeted Scraping**: Dynamically selects the best specific websites to scrape based on your query (e.g., pulling from LinkedIn & Indeed for jobs, or Amazon & TechRadar for products).
*   **Adaptive Data Extraction**: Uses Groq (LLaMA 3) to parse messy web pages and extract highly structured JSON data (like Salaries, Locations, Prices, Ratings) regardless of the website's layout.
*   **Semantic Ranking**: Re-ranks search results using SBERT (`sentence-transformers`) to ensure the most contextually relevant links appear first.
*   **Real-Time Streaming**: Built with Server-Sent Events (SSE). The UI streams the AI's "thought process" (Planning → Searching → Ranking → Extracting) so you never stare at a frozen loading screen.
*   **Premium Glassmorphic UI**: A stunning dark-mode Next.js frontend animated with Framer Motion.

---

## 🏗️ Architecture

```mermaid
graph LR
    User([User]) --> UI[Next.js Frontend]
    UI <-->|Streams Data| API[FastAPI Backend]
    
    subgraph "AI Pipeline"
        API --> Plan[1. Plan & Target]
        Plan --> Scrape[2. Scrape Web]
        Scrape --> Rank[3. Semantic Rank]
        Rank --> Extract[4. Extract & Summarize]
    end
    
    Plan -.-> Groq[(Groq LLM)]
    Scrape -.-> Tavily[(Tavily API)]
```

The project is split into two distinct parts:

1.  **Frontend (`/frontend`)**
    *   **Tech Stack**: Next.js 15, React 19, Tailwind CSS v4, Framer Motion, Lucide Icons.
    *   **Role**: Handles the user interface, listens to the SSE stream from the backend, and dynamically renders cards depending on the data type returned.
2.  **Backend (`/backend`)**
    *   **Tech Stack**: FastAPI, LangGraph, Groq API, Tavily API, Sentence Transformers.
    *   **Role**: Orchestrates the 5-step AI pipeline (Plan → Search → Rank → Extract → Summarize).

For a deep dive into how the LangGraph pipeline works, see the architecture documentation.

---

## 🛠️ Getting Started

### Prerequisites
*   Node.js (v18+)
*   Python 3.10+
*   API Keys for **Groq** and **Tavily**.

### 1. Backend Setup
Navigate to the backend directory and set up your environment:
```bash
cd backend
python -m venv .venv
# Activate virtual environment
# Windows: .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the `/backend` folder with your API keys:
```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Start the backend server:
```bash
uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup
Open a new terminal, navigate to the frontend directory, and start the Next.js server:
```bash
cd frontend
npm install
npm run dev
```

### 3. Usage
Open your browser and navigate to `http://localhost:3000`. Type a query like:
*   *"Find me remote Python developer jobs posted this week."*
*   *"What is the best budget mechanical keyboard under $100?"*
*   *"Top AI conferences happening in Europe in 2026."*

---
### Demo Video
https://github.com/user-attachments/assets/32a1a24f-e01d-4e51-9acb-67d662bc7107

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

## 📝 License
This project is open-source and available under the MIT License.
