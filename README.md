# 🤖 Weekend Wizard Agent - Agentic AI CLI (Ollama + MCP)

Your friendly AI agent for the weekend! 🌞  
It can chat, fetch weather, recommend books, tell jokes, show dog pictures, and even provide trivia — all **locally, agentically, and with no API keys**.

Unlike a simple AI, this agent **decides which tools to use**, executes them via MCP, and outputs results in **strict JSON** or friendly human-readable responses.

---

### 🚀 Features
- 🧠 **Agentic AI** – Not just chat: decides which tools to call and when.
- 🌤️ **Weather & Location** – Geocode cities, get current weather, or a friendly weather summary.
- 📚 **Book Recommendations** – Pulls curated lists from Open Library.
- 😂 **Jokes & Fun** – Safe jokes, trivia, and random dog images for weekend vibes.
- 🛠️ **Strict JSON Tooling** – Ensures structured, machine-readable outputs.
- 💻 **Local & Private** – Runs entirely offline, no cloud API keys needed.
- 🔄 **CLI Interactive** – Terminal-based chat for easy usage.

---

### 🧩 Tech Stack
| Component       | Tool | Description |
|-----------------|------|-------------|
| LLM             | [Ollama](https://ollama.ai/) | Runs Mistral 7B locally for reasoning and tool orchestration |
| Agentic Logic   | Custom Python MCP Server | Manages tools, JSON validation, and agent decisions |
| Tools (MCP)     | Python Functions | Weather, geocoding, books, jokes, trivia, dog pics |
| Async Framework | `asyncio` + `contextlib` | Handles asynchronous tool calls and conversation loop |
| HTTP Requests   | `requests` | Fetches data from public APIs (Open-Meteo, Open Library, JokeAPI, Dog CEO, Open Trivia) |

---

### Installation
```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/WeekendWizard_AI.git
cd WeekendWizard_AI

# 2. Create and activate a virtual environment
python -m venv env
# Windows
env\Scripts\activate
# macOS/Linux
source env/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Install Ollama model
ollama pull mistral:7b

# 5. ▶️ Run the agent
python agent_fun.py server_fun.py
```


