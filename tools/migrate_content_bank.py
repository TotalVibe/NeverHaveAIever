#!/usr/bin/env python3
"""Convert the old tag-based prompt sheet into the group-checkbox format.

Usage:
    python3 tools/migrate_content_bank.py OLD.csv NEW.csv REVIEW.csv

NEW.csv   paste-ready sheet: type,category,level,tier,text,emoji + 7 group columns
REVIEW.csv rows the script had to guess about, so a human can check them
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_content_rows import NEW_ROWS

GROUPS = ['boys', 'girls', 'lesbians', 'gays', 'couples', 'families', 'coworkers']
IDENTITIES = {'boys', 'girls', 'lesbians', 'gays'}
HEADERS = ['type', 'category', 'level', 'tier', 'text', 'emoji'] + GROUPS

# Old tag -> identity groups (who the row is written for)
TAG_IDENTITIES = {
    'audience:men': {'boys', 'gays'},
    'audience:women': {'girls', 'lesbians'},
}
SPECIFIC_QUEER = {
    'audience:lesbian_women': {'lesbians'}, 'audience:queer_women': {'lesbians'},
    'combo:lgbtq_women': {'lesbians'},
    'audience:gay_men': {'gays'}, 'audience:queer_men': {'gays'},
    'combo:lgbtq_men': {'gays'},
}
TAG_TOPICS = {
    'audience:couples': {'couples'},
    'audience:family': {'families'}, 'context:family_dynamics': {'families'},
    'context:parenting': {'families'}, 'combo:family_couples': {'families', 'couples'},
    'audience:coworkers': {'coworkers'}, 'context:workplace': {'coworkers'},
    'combo:lgbtq_coworkers': {'coworkers'},
}

# Anatomy cues: who can plausibly play a row that names these body parts
MALE_CUE = re.compile(r"\b(cock|dick|blowjob|deep-throat\w*|boner|erection|smegma)\b|get sucked a dick", re.I)
FEMALE_CUE = re.compile(r"\b(pussy|vagina|clit|queef\w*|period sex|ate out|eat out|eat-out|tits|boobs)\b", re.I)
MALE_SET = {'boys', 'girls', 'gays'}
FEMALE_SET = {'girls', 'boys', 'lesbians'}

# Hand decisions: (text regex, identities or None, topics or None). First match wins.
OVERRIDES = [
    (r'^pegged a man|strap-on|scissor', {'girls', 'lesbians'}, None),
    (r'cock cage|gay leather|gay sauna', {'gays'}, None),
    (r'^leaked through my underwear|^queefed loud|^squirted on', {'girls', 'lesbians'}, None),
    (r'queefed on a cock', {'girls'}, None),
    (r'^jerked off a guy', {'girls', 'gays'}, None),
    (r'on my period', {'girls', 'lesbians'}, None),
    (r'chosen queer family', {'lesbians', 'gays'}, set()),
    (r'lied about my job to impress a lover', None, set()),
]

AUTO_TOPICS = [
    ('families', re.compile(r"\b(mom|mum|dad|parents?|siblings?|step-\w+|cousin|family|brother|sister|kids?|children|grandparents?|aunt|uncle|in-laws?)\b", re.I)),
    ('coworkers', re.compile(r"\b(boss|coworkers?|colleagues?|office|manager|client|HR)\b", re.I)),
    ('couples', re.compile(r"\b(partner|girlfriend|boyfriend|husband|wife|spouse)\b", re.I)),
]
CHAUVINIST = re.compile(r"\b(bitch\w*|slut\w*|whore|hoe|bimbo|man up|like a girl|sandwich)\b", re.I)
EXPLICIT = re.compile(r"\b(blowjob|cock|dick|pussy|cum|came|coming|fisted|fingered|penetrat\w*|rim\w*|squirt\w*|strap-on|ass|gang-banged|deep-throat\w*|tits|nipple|jerk\w*|orgasm|masturbat\w*|sex|fuck\w*|threesome|foursome)\b", re.I)


def tag_groups(tags):
    identities = set()
    specific = set()
    topics = set()
    for tag in tags:
        identities |= TAG_IDENTITIES.get(tag, set())
        specific |= SPECIFIC_QUEER.get(tag, set())
        topics |= TAG_TOPICS.get(tag, set())
    if specific:
        identities |= specific
    elif 'audience:lgbtq' in tags:
        identities |= {'lesbians', 'gays'}
    return identities, topics


def migrate_row(row):
    text = row['text']
    tags = [t for t in (row.get('tags') or '').split('|') if t]
    identities, topics = tag_groups(tags)
    notes = []
    old_ids = set(identities)

    override = next(((i, t) for pattern, i, t in OVERRIDES if re.search(pattern, text, re.I)), None)
    if override:
        if override[0] is not None:
            identities = set(override[0])
        if override[1] is not None:
            topics = set(override[1])
        notes.append('hand decision')
    else:
        male, female = bool(MALE_CUE.search(text)), bool(FEMALE_CUE.search(text))
        if male != female:
            identities = set(MALE_SET if male else FEMALE_SET)
        if not tags:
            for group, pattern in AUTO_TOPICS:
                if pattern.search(text):
                    topics.add(group)
                    notes.append(f'topic guessed from wording: {group}')
    if identities != old_ids and not override:
        notes.append(f'identity set from wording (tags said: {sorted(old_ids) or "none"})')
    if CHAUVINIST.search(text):
        notes.append('check tone: slur/chauvinistic wording')
    if row['level'] in ('spicy', 'unhinged') and not identities and EXPLICIT.search(text):
        notes.append('explicit but shown to every identity')
    return identities | topics, notes


def write_row(writer, row, groups):
    writer.writerow([
        row['type'], row['category'] if row['type'] == 'question' else '',
        row['level'], row['tier'], row['text'], row['emoji'],
        *['TRUE' if g in groups else 'FALSE' for g in GROUPS],
    ])


def main(old_path, new_path, review_path):
    with open(old_path, encoding='utf-8-sig', newline='') as handle:
        old_rows = list(csv.DictReader(handle))
    existing_text = {r['text'].strip().lower() for r in old_rows}

    review = []
    with open(new_path, 'w', encoding='utf-8', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(HEADERS)
        for number, row in enumerate(old_rows, start=2):
            groups, notes = migrate_row(row)
            write_row(writer, row, groups)
            if notes:
                review.append([number, row['level'] or row['category'], row['text'],
                               ','.join(sorted(groups)) or '(everyone)', '; '.join(notes)])
        added = 0
        for type_, category, level, tier, text, emoji, groups in NEW_ROWS:
            if text.strip().lower() in existing_text:
                continue
            write_row(writer, dict(type=type_, category=category, level=level, tier=tier,
                                   text=text, emoji=emoji), set(groups.split(',')) - {''})
            added += 1

    with open(review_path, 'w', encoding='utf-8', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['old_row', 'level', 'text', 'now_ticked', 'why'])
        writer.writerows(review)
    print(f'{len(old_rows)} old rows migrated, {added} new rows added, {len(review)} rows flagged for review')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
