from __future__ import annotations

import sys

from .agent import Agent
from .documents import DOCUMENT_STORE


def main() -> None:
    agent = Agent()
    DOCUMENT_STORE.load()
    print("MCP CLI chat. Type /quit or /exit to stop. Type /reload to reload documents.")
    print(f"Loaded {len(DOCUMENT_STORE.list_documents())} documents.")

    while True:
        try:
            user_input = input("you> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            return

        if not user_input:
            continue
        if user_input in {"/quit", "/exit"}:
            print("Bye.")
            return
        if user_input == "/reload":
            DOCUMENT_STORE.load(force=True)
            print(f"Reloaded {len(DOCUMENT_STORE.list_documents())} documents.")
            continue

        try:
            response = agent.chat(user_input)
        except Exception as exc:
            print(f"error> {exc}")
            continue

        print(f"agent> {response.output}")


if __name__ == "__main__":
    sys.exit(main())
