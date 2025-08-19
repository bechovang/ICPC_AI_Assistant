# ICPC AI Agent System

An autonomous multi-agent system designed to assist in solving competitive programming problems during ICPC-style contests. This system leverages local Large Language Models (LLMs) and a Retrieval-Augmented Generation (RAG) pipeline to analyze problems, devise strategies, generate code, and validate solutions.

## 🏆 Core Philosophy

The goal of this project is not to replace the human competitor but to act as an incredibly fast and knowledgeable **assistant**. It automates the tedious parts of problem-solving (parsing, boilerplate code, searching for standard algorithms) so the competitor can focus on the hard parts: understanding complex problem logic and debugging nuanced solutions.

## 🛠️ System Architecture

The system operates as a pipeline of specialized agents, managed by an orchestrator:

1.  **Orchestrator (`main.py`):** The main entry point. It takes a raw problem statement as input and coordinates the workflow between agents.

2.  **Analysis Agent:** Parses the raw text of a problem statement, extracting structured data like the problem title, subtasks, constraints, and sample input/output cases.

3.  **Strategy Agent:** The "coach" of the team. For each subtask, it queries the RAG knowledge base to find the most suitable algorithm or data structure. It can also employ hard-coded analysis for specific, recognizable problem patterns.

4.  **Coding Agent:** The primary programmer. It takes the strategy and problem context, then prompts the LLM to generate a complete, runnable C++ solution. Its prompts are heavily engineered to guide the LLM effectively.

5.  **Validation Agent:** The tester. It automatically compiles the generated C++ code and runs it against the sample cases extracted by the Analysis Agent, reporting any compilation errors, runtime errors, or wrong answers.

## 🧠 The Knowledge Base (RAG)

The power of the `StrategyAgent` comes from a custom, high-quality knowledge base located in the `data/` directory.

-   **`data/algorithms/`**: Contains detailed information about algorithms and data structures in a structured `JSON V2.0` format. Each file includes:
    -   Aliases, categories, and a summary for better searchability.
    -   Structured complexity analysis.
    -   Detailed theory and common pitfalls.
    -   Multiple C++ implementations for different variations.
    -   **Crucially**, example problems with rich descriptions and tags, enabling semantic matching between a new problem and known patterns.
-   **`data/templates/`**: Stores boilerplate C++ code templates used by the `CodingAgent`.

## 🚀 Getting Started

### Prerequisites

-   Python 3.9+
-   A C++ compiler (like `g++`) installed and accessible in your system's PATH.
-   [Ollama](https://ollama.com/) installed and running.

### 1. Setup

Clone the repository and install the required Python packages:

```bash
git clone <your-repo-url>
cd ICPC_AI_Assistant
pip install -r requirements.txt
```
*(You would need to create a `requirements.txt` file containing `langchain`, `langchain-community`, `chromadb`, `sentence-transformers`, `ollama`, etc.)*

### 2. Download a Local LLM

This system is optimized for speed using a lightweight model, but can be configured for more powerful ones.

```bash
# Recommended for speed
ollama pull tinydolphin:1.1b

# Recommended for higher quality results (if you have enough RAM/VRAM)
ollama pull deepseek-coder:6.7b
```

Make sure to update the `model` name in `rag_system.py` to match your choice.

### 3. Build the Knowledge Base

Before the first run, or anytime you update the `data/` directory, you must build the vector store:

```bash
# This will read all JSON files, process them, and create the `vectorstore` directory.
python rag_system.py
```

### 4. Run the Solver

To solve a problem, run the main orchestrator:

```bash
python main.py
```

The system will prompt you to paste the problem statement. After pasting, type `---` on a new line and press Enter. The agents will then begin their work, and solution files will be generated in the root directory.

---

## 🚧 Current Issues & Future Development Roadmap

This project is in active development. The following are known issues and areas for future improvement. Contributions are welcome!

### 📌 Known Issues (Short-Term Fixes)

1.  **Low-Quality Code from Small LLMs:**
    -   **Problem:** The current `tinydolphin:1.1b` model is very fast but often produces syntactically incorrect, incomplete, or logically flawed code, especially for problems that don't exactly match a pattern in the knowledge base.
    -   **Proposed Solution:** Implement a "Code Correction" loop. If the `ValidationAgent` fails, feed the error message and the faulty code back to the `CodingAgent` with a prompt like: `"This code failed with the following error: [error]. Please fix it."`

2.  **Rigid `AnalysisAgent` Regex:**
    -   **Problem:** The regex for extracting sample cases can fail if the problem statement uses unusual formatting (e.g., "Testcase 1", "Input:", "Output:").
    -   **Proposed Solution:** Develop a more robust, multi-stage parsing strategy. First, split the text into logical blocks (Problem Statement, Input, Output, Note, etc.). Then, apply regex within these specific blocks to improve accuracy.

3.  **StrategyAgent's Reliance on Keywords:**
    -   **Problem:** The current "special analysis" for the "Lever" problem relies on a simple keyword match in the title. This is not scalable.
    -   **Proposed Solution:** Create a "Problem Classifier" that runs before the `StrategyAgent`. This classifier could be a simple rule-based engine or even a fine-tuned small model that tags a problem (e.g., `["graph", "shortest_path"]`, `["dp", "knapsack"]`) based on its text, providing better input for the RAG query.

### 🌱 Future Development (Long-Term Vision)

1.  **Hierarchical Agent Teams:**
    -   **Vision:** Instead of a linear pipeline, create a manager-worker agent structure. A "Chief Agent" would analyze the problem and delegate tasks to specialized agents. For a graph problem, it might invoke a `GraphTheoryAgent`; for a geometry problem, a `GeometryAgent`. This would allow for much deeper specialization.

2.  **Automated Knowledge Base Expansion:**
    -   **Vision:** Create an agent that can browse contest sites like Codeforces and AtCoder. When it finds a new problem and its official "editorial" (solution analysis), it can automatically parse the editorial and the accepted solutions to create a new `.json` knowledge file and add it to the `data/algorithms` directory. This would make the system self-improving over time.

3.  **Interactive Debugging Agent:**
    -   **Vision:** When a solution fails on a custom test case provided by the user, an `InteractiveDebuggerAgent` would kick in. It would ask the user for clarifying questions, suggest where to place print statements (`cout`), and analyze the output to help pinpoint the logical flaw, simulating a pair-programming debugging session.

4.  **Fine-Tuning a Specialized Model:**
    -   **Vision:** The ultimate goal. Collect a large dataset of (problem statement, C++ solution) pairs from competitive programming platforms. Use this dataset to fine-tune a small-to-medium open-source LLM (like a 3B or 7B parameter model). A specialized, fine-tuned model would understand the nuances of competitive programming far better than any general-purpose model, leading to a massive leap in code quality and strategic insight.