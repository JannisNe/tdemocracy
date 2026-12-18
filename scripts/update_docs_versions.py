import sys
from pathlib import Path


def add_docs_version(conf_path: Path, version: str) -> None:
    text = conf_path.read_text()
    entry = f'        ("v{version}", f"{{docs_base_url}}/v{version}/"),'
    start_marker = '    "docs_versions": [\n'
    start = text.index(start_marker) + len(start_marker)
    end = text.index("    ],", start)

    if entry not in text[start:end]:
        text = f"{text[:end]}{entry}\n{text[end:]}"
        conf_path.write_text(text)


if __name__ == "__main__":
    add_docs_version(Path(sys.argv[1]), sys.argv[2])
