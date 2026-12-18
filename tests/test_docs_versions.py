from scripts.update_docs_versions import add_docs_version


def test_add_docs_version_preserves_existing_versions_and_appends_new_one(tmp_path):
    conf = tmp_path / "conf.py"
    conf.write_text(
        "html_context = {\n"
        '    "docs_versions": [\n'
        '        ("latest", f"{docs_base_url}/latest/"),\n'
        '        ("v0.0.8", f"{docs_base_url}/v0.0.8/"),\n'
        "    ],\n"
        "}\n"
    )

    add_docs_version(conf, "0.0.9")
    add_docs_version(conf, "0.0.9")

    assert conf.read_text().count('("v0.0.8", f"{docs_base_url}/v0.0.8/"),') == 1
    assert conf.read_text().count('("v0.0.9", f"{docs_base_url}/v0.0.9/"),') == 1
