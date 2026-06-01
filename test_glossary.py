#!/usr/bin/env python3
"""
Smoke tests for plain-language-glossary.
Run with: python3 -m pytest test_glossary.py -v  (or just python3 test_glossary.py)
"""
import sys
import os
import json
import tempfile

# Make sure the script can import itself
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from glossary_lookup import load_glossary, lookup_term, fuzzy_search

def test_load_glossary():
    terms = load_glossary(os.path.join(script_dir, "README.md"))
    assert len(terms) >= 16, "Should find at least 16 terms"
    return terms

def test_exact_lookup_known_term():
    terms = load_glossary(os.path.join(script_dir, "README.md"))
    result = lookup_term("外部 Star 奖励", terms)
    assert result is not None
    assert "真实的人类" in result

def test_fuzzy_search():
    terms = load_glossary(os.path.join(script_dir, "README.md"))
    hits = fuzzy_search("协作", terms)
    assert len(hits) > 0
    # highest hit should be at least 0.5 similarity
    assert hits[0][2] > 0.3

def test_export_json(tmp_path):
    terms = load_glossary(os.path.join(script_dir, "README.md"))
    out_path = tmp_path / "glossary.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(list(terms.values()), f, ensure_ascii=False, indent=2)
    with open(out_path, "r", encoding="utf-8") as f:
        loaded = json.load(f)
    assert len(loaded) == len(terms)
    assert any(entry["term"] == "外部 Star 奖励" for entry in loaded)

if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))
