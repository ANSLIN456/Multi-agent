# Multi-Agent Orchestration System

A local, general-purpose multi-agent system built with **LangGraph** and **Ollama**.
An orchestrator agent reads your task, decides which specialists it needs
(researcher, coder, data analyst — any combination), runs them in sequence,
then a reviewer checks the work and an aggregator produces the final answer.

**Live demo:** coming soon


```
User Task
   |
Orchestrator (decides which agents are needed)
   |
   +--> Researcher   (web search, summarizes)
   +--> Coder        (writes + executes Python)
   +--> Data Analyst (pandas analysis on a CSV)
   |
Reviewer (checks outputs for correctness)
   |
Aggregator (combines everything into final answer)
   |
Final Output
```

## Setup

1. **Install Ollama** (if you haven't): https://ollama.com/download

2. **Pull the model:**
   ```bash
   ollama pull qwen2.5:7b
   ```
   (If your machine is limited on RAM, `qwen2.5:3b` or `llama3.2:3b` are lighter alternatives —
   just update `OLLAMA_MODEL` in `config.py`.)

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Make sure Ollama is running** (it usually starts automatically after install;
   otherwise run `ollama serve` in a separate terminal).

## Usage

```bash
# Simple coding task
python main.py "Write a script that finds all prime numbers under 100"

# Research task
python main.py "What are the latest developments in solid-state batteries?"

# Data analysis (needs a CSV)
python main.py "Find the average and correlation between columns" --csv data.csv

# Task that needs multiple agents (orchestrator decides automatically)
python main.py "Research the current best practices for REST API rate limiting, then write example Python code implementing it"

# See the full execution trace (which agents ran, in what order)
python main.py "Your task" --trace
```

## First, sanity-check the routing (no Ollama required)

Before relying on the real model, you can verify the LangGraph wiring itself
is correct using a mocked LLM:

```bash
python test_routing.py
```

This confirms the orchestrator → specialist(s) → reviewer → aggregator flow
works for 1-agent, 2-agent, and 3-agent plans without needing Ollama running.

## Project structure

```
multi_agent_system/
├── main.py              # CLI entry point
├── graph.py              # LangGraph StateGraph wiring (the orchestration logic)
├── state.py               # Shared state schema (the "shared memory" flowing between agents)
├── memory.py              # Persistent cross-session memory (JSON file)
├── llm.py                 # ChatOllama wrapper + JSON extraction helper
├── config.py               # Model name, temperatures, timeouts — tweak here
├── test_routing.py          # Mocked test of the graph logic (no Ollama needed)
├── agents/
│   ├── orchestrator.py     # Decides which agents are needed
│   ├── researcher.py        # Web search + summarize
│   ├── coder.py              # Write + execute Python
│   ├── data_analyst.py        # Write + execute pandas analysis
│   ├── reviewer.py             # Reviews all outputs
│   └── aggregator.py            # Combines into final answer
├── tools/
│   ├── search_tool.py       # DuckDuckGo search wrapper
│   └── code_tool.py           # Subprocess-based Python execution with timeout
└── memory_store/
    └── shared_memory.json    # Created automatically after first run
```

## How the "orchestration" actually works

This is the part that maps to the reel you showed me:

- **Task Decomposition**: `agents/orchestrator.py` prompts the LLM to output
  a JSON plan like `{"agents_needed": ["researcher", "coder"]}`.
- **Dynamic routing**: `graph.py`'s `route_next()` is a LangGraph *conditional
  edge* — after every node it checks `state["agents_needed"]` and
  `state["current_index"]` to decide which specialist runs next, looping
  until the plan is exhausted, then moving to the reviewer. This is what
  makes the pipeline different per task instead of a fixed A→B→C sequence.
- **Shared Memory**: the `AgentState` dict (see `state.py`) is passed through
  every node — each specialist reads what previous agents wrote (e.g. the
  coder can see the researcher's findings) and adds its own output.
  `memory.py` additionally persists a summary to disk so context can carry
  across separate runs of the program.
- **Feedback loop**: the reviewer agent inspects every specialist's output
  (including code execution success/failure) before the aggregator writes
  the final answer — this is the "Reviewer Agent reviews output" step in
  the diagram.

## Known limitations (good to mention if this goes in your portfolio/thesis)

- Code execution uses a plain subprocess with a timeout — it's isolated
  enough for a personal/local tool, but it is **not** a hardened security
  sandbox (no filesystem/network restrictions). Don't expose this to
  untrusted input in a public deployment without adding real sandboxing
  (Docker, gVisor, or a service like Piston).
- The reviewer currently only *reports* issues — it doesn't loop back to
  re-run a failed agent. A natural extension: if `review_notes` indicates
  failure, route back to the relevant specialist instead of going straight
  to the aggregator (LangGraph conditional edges make this a small change
  in `graph.py`).
- Local 7B-class models are noticeably less reliable at strict JSON output
  and tool-use than GPT-4o/Claude — `llm.py`'s `extract_json()` and the
  orchestrator's fallback plan exist specifically to absorb that.

## Possible next steps

- Add a summary agent that writes a running log of every task + outcome
  (you already have `memory_store/shared_memory.json` as the foundation).
- Add a feedback loop: reviewer → back to failed specialist → re-review.
- Swap `ChatOllama` for `ChatAnthropic`/`ChatOpenAI` to compare local vs
  hosted model quality on the same graph — useful if this becomes a thesis
  comparison point.
