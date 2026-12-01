#!/usr/bin/env python3
"""List rows whose ticked groups look wider or narrower than the wording needs.

Usage:
    python3 tools/suggest_tick_changes.py --live  design/tick-suggestions.csv
    python3 tools/suggest_tick_changes.py bank.csv design/tick-suggestions.csv

Only suggests; it never edits the sheet. Row numbers match the sheet, so you can
jump straight to them. Rows from tools/new_content_rows.py are skipped for the
identity check, because those were written on purpose for one group.
"""
import csv
import io
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_content_rows import NEW_ROWS  # noqa: E402

LIVE_URL = 'https://docs.google.com/spreadsheets/d/1dWzE_-l4m1GKSitoKVYqiNGwAW85TZj774YvJkSQe6o/export?format=csv'
IDENTITIES = ['boys', 'girls', 'lesbians', 'gays']
TOPICS = ['couples', 'families', 'coworkers']

TOPIC_WORDS = {
    'families': r"\b(mom|mum|dad|parents?|siblings?|step-\w+|cousin|family|brother|sister|kids?|child\w*|grand\w+|aunt|uncle|in-laws?|school|relatives?)\b",
    'coworkers': r"\b(boss|co-?workers?|colleagues?|office|manager|client|HR|meeting|work|job)\b",
    'couples': r"\b(partner|girlfriend|boyfriend|husband|wife|spouse|anniversary|lover|relationship|married|engaged)\b",
}
IDENTITY_WORDS = re.compile(
    r"\b(cock|dick|blowjob|fleshlight|pussy|queef\w*|squirt\w*|underwear|deep-throat\w*|eat-out|ate out|eat out|strap-on|pegg\w*|scissor\w*|lesbian\w*|gay|gays|queer|"
    r"guy|guys|girl|girls|girlies|man|men|woman|women|boys?|lads?|period|bra|vibrator|bachelor|stag|hen|"
    r"bear party|drag|pride)\b", re.I)


def load(path):
    if path == '--live':
        with urllib.request.urlopen(LIVE_URL, timeout=30) as response:
            return io.StringIO(response.read().decode('utf-8-sig'), newline='')
    return open(path, encoding='utf-8-sig', newline='')


def main(source, out_path):
    written_for_a_group = {text.strip().lower() for *_, text, _emoji, groups in
                           [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in NEW_ROWS]
                           if set(groups.split(',')) & set(IDENTITIES)}
    suggestions = []
    for number, row in enumerate(csv.DictReader(load(source)), start=2):
        text = row['text']
        identities = [g for g in IDENTITIES if row[g].upper() == 'TRUE']
        topics = [g for g in TOPICS if row[g].upper() == 'TRUE']
        keep_topics = [g for g in topics if re.search(TOPIC_WORDS[g], text, re.I)]
        drop_topics = [g for g in topics if g not in keep_topics]
        keep_identities = identities
        reasons = []
        if drop_topics:
            reasons.append(f'wording never mentions {", ".join(drop_topics)}, so it is locked behind the chip for no reason')
        # Rows with an identity AND a topic ticked were widened on purpose ("any ticked group"), so leave them
        if (identities and not topics and not IDENTITY_WORDS.search(text)
                and text.strip().lower() not in written_for_a_group):
            keep_identities = []
            reasons.append('no gendered or anatomical wording; fine for any group')
        if not reasons:
            continue
        now = identities + topics
        suggested = keep_identities + keep_topics
        suggestions.append([number, row['level'] or row['category'], text,
                            ', '.join(now) or '(everyone)', ', '.join(suggested) or '(everyone)',
                            '; '.join(reasons)])

    with open(out_path, 'w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['sheet_row', 'level', 'text', 'ticked_now', 'suggested', 'why'])
        writer.writerows(suggestions)
    print(f'{len(suggestions)} rows to look at; written to {out_path}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
