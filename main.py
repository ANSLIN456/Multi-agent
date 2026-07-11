"""
CLI entry point for the multi-agent orchestration system.

Usage:
    python main.py "your task here"
    python main.py "analyze this dataset" --csv path/to/data.csv
"""

import argparse
from graph import build_graph
from memory import load_memory, save_memory


def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Orchestration System")
    parser.add_argument("task", type=str, help="The task you want the system to complete")
    parser.add_argument("--csv", type=str, default=None, help="Optional path to a CSV file")
    parser.add_argument("--trace", action="store_true", help="Print the execution trace")
    args = parser.parse_args()

    app = build_graph()
    memory = load_memory()

    initial_state = {
        "task": args.task,
        "csv_path": args.csv,
        "memory": memory,
        "trace": [],
    }

    print(f"\nRunning task: {args.task}\n{'-'*60}")
    final_state = app.invoke(initial_state)

    if args.trace:
        print("\n--- Execution trace ---")
        for line in final_state.get("trace", []):
            print(line)

    print("\n--- Final Output ---\n")
    print(final_state.get("final_output", "[no output produced]"))

    save_memory(final_state.get("memory", {}))
    print(f"\n{'-'*60}\nMemory saved to memory_store/shared_memory.json")


if __name__ == "__main__":
    main()
