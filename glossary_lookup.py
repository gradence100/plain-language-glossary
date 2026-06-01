#!/usr/bin/env python3
"""
glossary_lookup.py — Zero-dependency plain-language glossary CLI.

Turns a Markdown README table of "black jargon -> plain language" into a quick
lookup tool. It supports exact lookup, fuzzy search, listing all terms, and
JSON export — all with nothing but Python's standard library.

Usage examples:
  python3 glossary_lookup.py "message_id / reply_to_message_id"
  python3 glossary_lookup.py fuzzy "star reward"
  python3 glossary_lookup.py list
  python3 glossary_lookup.py export glossary.json
"""
import sys
import re
import json
import difflib


def load_glossary(readme_path="README.md"):
    terms = {}
    with open(readme_path, 'r', encoding='utf-8') as f:
        lines = f.read().splitlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if '黑话/术语' in line and ('大白话' in line or 'plain language' in line.lower()):
            i += 1
            if i >= len(lines):
                break
            sep_line = lines[i].strip()
            # Matches most markdown table separator rows that contain at least two dash blocks
            if '-' in sep_line and '|' in sep_line:
                i += 1
                while i < len(lines):
                    data_line = lines[i].strip()
                    if not data_line.startswith('|'):
                        break
                    cols = [col.strip() for col in data_line.split('|')[1:-1]]
                    if len(cols) >= 2:
                        term, definition = cols[0], cols[1]
                        if term and definition:
                            terms[term.lower()] = {'term': term, 'definition': definition}
                    i += 1
                break
        i += 1
    return terms


def lookup_term(term, glossary):
    key = term.lower()
    if key in glossary:
        return glossary[key]['definition']
    return None


def fuzzy_search(query, glossary, cutoff=0.35):
    results = []
    query_lower = query.lower()
    for key, entry in glossary.items():
        score = difflib.SequenceMatcher(None, query_lower, key).ratio()
        if score >= cutoff:
            results.append((entry['term'], entry['definition'], round(score, 2)))
    return sorted(results, key=lambda x: -x[2])


def main():
    glossary = load_glossary()
    subcommands = {'lookup', 'fuzzy', 'list', 'export'}

    if len(sys.argv) < 2:
        print("Usage:")
        print(f"  python3 {sys.argv[0]} <term>")
        print(f"  python3 {sys.argv[0]} lookup <term>")
        print(f"  python3 {sys.argv[0]} fuzzy <partial-word>")
        print(f"  python3 {sys.argv[0]} list")
        print(f"  python3 {sys.argv[0]} export <output.json>")
        return 1

    first_arg = sys.argv[1]
    if first_arg in subcommands:
        subcmd = first_arg
        if subcmd == 'lookup':
            if len(sys.argv) < 3:
                print("Missing term to lookup")
                return 1
            term = sys.argv[2]
            result = lookup_term(term, glossary)
            if result is None:
                print(f"Not found. Try fuzzy search: python3 {sys.argv[0]} fuzzy '{term}'")
                return 1
            print(f"{term} -> {result}")
        elif subcmd == 'fuzzy':
            if len(sys.argv) < 3:
                print("Missing query word")
                return 1
            query = sys.argv[2]
            hits = fuzzy_search(query, glossary)
            if not hits:
                print("No close matches found.")
                return 1
            for term, definition, score in hits:
                print(f"[{score}] {term} -> {definition}")
        elif subcmd == 'list':
            for entry in glossary.values():
                print(f"- {entry['term']}: {entry['definition']}")
        elif subcmd == 'export':
            if len(sys.argv) < 3:
                print("Missing output JSON path")
                return 1
            out_path = sys.argv[2]
            with open(out_path, 'w', encoding='utf-8') as f:
                json.dump(list(glossary.values()), f, ensure_ascii=False, indent=2)
            print(f"Exported {len(glossary)} terms to {out_path}")
    else:
        term = first_arg
        result = lookup_term(term, glossary)
        if result is None:
            hits = fuzzy_search(term, glossary)
            if hits:
                print(f"Not exact match. Close matches:")
                for t, d, s in hits:
                    print(f"  [{s}] {t} -> {d}")
                return 1
            print(f"Not found. No close matches found.")
            return 1
        print(f"{term} -> {result}")
    return 0


if __name__ == "__main__":
    exit(main())
