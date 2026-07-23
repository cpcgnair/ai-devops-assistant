import sys

from app.rag import RunbookStore


def main() -> None:
    query = " ".join(sys.argv[1:]) or "Why is a pod restarting continuously?"
    print(RunbookStore().search_as_text(query))


if __name__ == "__main__":
    main()
