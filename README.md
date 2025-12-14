# 🛠️ Coder Buddy

**Coder Buddy** is an AI-powered coding assistant built with [LangGraph](https://github.com/langchain-ai/langgraph).  
It works like a multi-agent development team that can take a natural language request and transform it into a complete, working project — file by file — using real developer workflows.

---

## 🏗️ Architecture

- **Planner Agent** – Analyzes your request and generates a detailed project plan.
- **Architect Agent** – Breaks down the plan into specific engineering tasks with explicit context for each file.
- **Coder Agent** – Implements each task, writes directly into files, and uses available tools like a real developer.

<div style="text-align: center;">
    <img src="resources/coder_buddy_diagram.png" alt="Coder Agent Architecture" width="90%"/>
</div>

---

## 🧰 Tech Stack

### Backend
- **FastAPI** – High-performance backend server for handling prompt requests, agent orchestration, and code generation.
- **Python 3.10+** – Core language used for backend logic and agent workflows.

### Frontend
- **Streamlit** – Web-based UI for entering prompts, triggering code generation, previewing outputs, and downloading generated projects as ZIP files.

### AI & Agent Framework
- **LangGraph** – Orchestrates the multi-agent workflow (Planner → Architect → Coder).
- **LangChain** – Provides LLM abstractions, prompt templates, and agent utilities.
- **Groq Cloud** – High-speed LLM inference for planning and code generation.

### Tooling & Utilities
- **uv** – Fast Python package manager and virtual environment manager.
- **python-dotenv** – Environment variable management.
- **UUID (Python stdlib)** – Unique project identification.
- **zipfile (Python stdlib)** – Packaging generated projects into downloadable ZIP archives.

### Server & Communication
- **Uvicorn** – ASGI server for running the FastAPI backend.
- **REST APIs** – Communication between Streamlit frontend and FastAPI backend.

---

## 🔁 Application Flow

1. User enters a prompt in the **Streamlit** interface  
2. The prompt is sent to the **FastAPI** backend  
3. **LangGraph agents** collaboratively plan and generate the project  
4. Files are written to disk in an isolated workspace  
5. The project is packaged into a ZIP file and returned for download  

---

## 🚀 Getting Started
### Prerequisites
- Make sure you have uv installed, follow the instructions [here](https://docs.astral.sh/uv/getting-started/installation/) to install it.
- Ensure that you have created a groq account and have your API key ready. Create an API key [here](https://console.groq.com/keys).

### ⚙️ **Instsllstion and Startup**
- Create a virtual environment using: `uv venv` and activate it using `source .venv/bin/activate`
- Install the dependencies using: `uv pip install -r pyproject.toml`
- Create a `.env` file and add the variables and their respective values mentioned in the `.sample_env` file

Now that we are done with all the set-up & installation steps we can start the application using the following command:
  ```bash
    python run.py
  ```

### 🧪 Example Prompts
- Create a to-do list application using html, css, and javascript.
- Create a simple calculator web application.
- Create a simple blog API in FastAPI with a SQLite database.