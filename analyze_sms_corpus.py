import argparse
from collections import Counter, defaultdict
from pathlib import Path


LABELS = {"ham", "spam"}


def read_corpus(path: Path) -> tuple[str, str]:
    data = path.read_bytes()
    try:
        return data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return data.decode("cp1252"), "cp1252"


def analyze(text: str) -> dict:
    labels = Counter()
    malformed = []
    message_rows = defaultdict(list)
    empty_messages = []

    for line_number, line in enumerate(text.splitlines(), start=1):
        parts = line.split("\t", 1)
        if len(parts) != 2 or parts[0] not in LABELS:
            malformed.append((line_number, line[:100]))
            continue

        label, message = parts
        labels[label] += 1
        if not message.strip():
            empty_messages.append(line_number)
        message_rows[message].append((line_number, label))

    duplicate_groups = {
        message: rows
        for message, rows in message_rows.items()
        if len(rows) > 1
    }
    duplicate_rows = sum(len(rows) - 1 for rows in duplicate_groups.values())
    conflicting_duplicates = {
        message: rows
        for message, rows in message_rows.items()
        if len(rows) > 1
        and len({row_label for _, row_label in rows}) > 1
    }

    return {
        "labels": labels,
        "malformed": malformed,
        "empty_messages": empty_messages,
        "duplicate_groups": duplicate_groups,
        "duplicate_rows": duplicate_rows,
        "conflicting_duplicates": conflicting_duplicates,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate the SMS Spam Collection TSV corpus."
    )
    parser.add_argument(
        "corpus",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("SMSSpamCollection"),
    )
    parser.add_argument(
        "--clean",
        type=Path,
        help="Write a UTF-8 copy containing only valid, non-empty ham/spam rows.",
    )
    parser.add_argument(
        "--deduplicate",
        action="store_true",
        help="Remove exact duplicate messages while writing --clean output.",
    )
    args = parser.parse_args()

    text, encoding = read_corpus(args.corpus)
    result = analyze(text)

    print(f"Encoding detected: {encoding}")
    print(f"Rows: {sum(result['labels'].values())}")
    print(f"Ham: {result['labels']['ham']}")
    print(f"Spam: {result['labels']['spam']}")
    print(f"Malformed rows: {len(result['malformed'])}")
    print(f"Empty messages: {len(result['empty_messages'])}")
    print(
        f"Duplicate rows: {result['duplicate_rows']} "
        f"in {len(result['duplicate_groups'])} message groups"
    )
    print(f"Conflicting duplicate groups: {len(result['conflicting_duplicates'])}")

    if result["malformed"]:
        print("Malformed row examples:")
        for line_number, line in result["malformed"][:10]:
            print(f"  line {line_number}: {line}")

    if args.clean:
        valid_lines = []
        seen_messages = set()
        for line in text.splitlines():
            parts = line.split("\t", 1)
            if (
                len(parts) == 2
                and parts[0] in LABELS
                and parts[1].strip()
            ):
                message = parts[1].strip()
                if args.deduplicate and message in seen_messages:
                    continue
                seen_messages.add(message)
                valid_lines.append(f"{parts[0]}\t{message}")
        args.clean.write_text(
            "\n".join(valid_lines) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        print(f"Wrote UTF-8 clean corpus: {args.clean}")

    return 1 if result["malformed"] or result["empty_messages"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
