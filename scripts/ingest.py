from app.rag import RunbookStore


def main() -> None:
    count = RunbookStore().ingest_directory()
    print(f"Indexed {count} runbook chunks.")


if __name__ == "__main__":
    main()
