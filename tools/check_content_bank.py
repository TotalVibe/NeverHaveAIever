#!/usr/bin/env python3
"""Check a prompt sheet export before it goes live.

Usage:
    python3 tools/check_content_bank.py bank.csv
    python3 tools/check_content_bank.py --live        (downloads the live Google Sheet)

Exits with 1 when any rule is broken, and prints how many prompts each kind of
group would see at each intensity, so thin spots are visible.
"""
import csv
import io
import re
import sys
import urllib.request

LIVE_URL = 'https://docs.google.com/spreadsheets/d/1dWzE_-l4m1GKSitoKVYqiNGwAW85TZj774YvJkSQe6o/export?format=csv'
BASE = ['type', 'category', 'level', 'tier', 'text', 'emoji']
GROUPS = ['boys', 'girls', 'lesbians', 'gays', 'couples', 'families', 'coworkers']
IDENTITIES = ['boys', 'girls', 'lesbians', 'gays']
TOPICS = ['couples', 'families', 'coworkers']
LEVELS = ['cheeky', 'spicy', 'unhinged']
QUESTION_CATEGORIES = {'spicy', 'cringe', 'party', 'wholesome'}
TIERS = ['sexual', 'chaotic', 'safe']

MALE_CUE = re.compile(r"\b(cock|dick|blowjob|deep-throat\w*|boner|erection|smegma)\b|get sucked a dick", re.I)
FEMALE_CUE = re.compile(r"\b(pussy|vagina|clit|queef\w*|period sex|ate out|eat out|eat-out|tits|boobs)\b", re.I)
QUEER_CODED = re.compile(r"\b(strap-on|pegg\w*|scissor\w*|lesbian\w*|gay|gays)\b", re.I)
EXPLICIT = re.compile(r"\b(blowjob|cock|dick|pussy|cum|fisted|fingered|penetrat\w*|rim\w*|squirt\w*|strap-on|gang-banged|deep-throat\w*|tits|nipple|jerk\w*|orgasm|masturbat\w*|sex|fuck\w*|threesome|foursome|naked|nude|kiss\w*|make out|make-out|hookup|hooked up|slept with|lap dance|kink|fetish)\b", re.I)

# What a player can pick on the customise screen, and what each pick resolves to
SCENARIOS = {
    'nothing ticked': (set(), set()),
    'boys': ({'boys'}, set()), 'girls': ({'girls'}, set()),
    'lesbians': ({'lesbians'}, set()), 'gays': ({'gays'}, set()),
    'couples': (set(), {'couples'}), 'families': (set(), {'families'}),
    'coworkers': (set(), {'coworkers'}),
    'boys + families': ({'boys'}, {'families'}),
    'lesbians + coworkers': ({'lesbians'}, {'coworkers'}),
}


def eligible(row_groups, identities, topics):
    """A row with nothing ticked is for everyone; otherwise any ticked group that matches is enough."""
    return not row_groups or bool(row_groups & (identities | topics))


def load(path):
    if path == '--live':
        with urllib.request.urlopen(LIVE_URL, timeout=30) as response:
            return io.StringIO(response.read().decode('utf-8-sig'), newline='')
    return open(path, encoding='utf-8-sig', newline='')


def main(path):
    errors, warnings = [], []
    rows = list(csv.reader(load(path)))
    headers = [h.strip() for h in rows[0]]
    if headers != BASE + GROUPS:
        sys.exit(f'Headers must be exactly: {", ".join(BASE + GROUPS)}')

    parsed = []
    for number, cells in enumerate(rows[1:], start=2):
        if not any(c.strip() for c in cells):
            continue
        cells = [c.strip() for c in cells] + [''] * (len(headers) - len(cells))
        r = dict(zip(headers, cells))
        problem = lambda message: errors.append(f'row {number}: {message} ({r["text"][:50]})')
        flags = {}
        for g in GROUPS:
            value = r[g].upper()
            if value not in ('TRUE', 'FALSE', ''):
                problem(f'{g} must be a checkbox (TRUE/FALSE), got "{r[g]}"')
            flags[g] = value == 'TRUE'
        groups = {g for g, on in flags.items() if on}
        if not r['text']:
            problem('no text')
        if r['type'] == 'question':
            if r['category'] not in QUESTION_CATEGORIES:
                problem('unknown question category')
            if r['tier']:
                problem('questions cannot have a tier')
            if r['category'] == 'spicy' and r['level'] not in LEVELS:
                problem('spicy questions need a level')
            if r['category'] != 'spicy' and r['level']:
                problem('only spicy questions have a level')
        elif r['type'] == 'dare':
            if r['category']:
                problem('dares do not use category any more; leave it blank')
            if r['level'] not in LEVELS:
                problem('dares need a level')
            if (r['level'] == 'unhinged') != (r['tier'] in TIERS):
                problem('only unhinged dares have a tier (sexual, chaotic, safe)')
        else:
            problem('type must be question or dare')

        text = r['text']
        male, female = bool(MALE_CUE.search(text)), bool(FEMALE_CUE.search(text))
        if r['level'] == 'cheeky' and EXPLICIT.search(text):
            problem('cheeky rows must stay vanilla (explicit or romantic wording)')
        if r['category'] in ('cringe', 'party', 'wholesome') and (male or female):
            problem('anatomy wording in a deck that has no intensity level')
        if (male or female or QUEER_CODED.search(text)) and not groups & set(IDENTITIES):
            problem('names body parts or an identity but no identity box is ticked')
        if male and not female and 'lesbians' in groups:
            problem('names male anatomy but lesbians is ticked')
        if female and not male and 'gays' in groups:
            problem('names female anatomy but gays is ticked')
        parsed.append((r, groups))

    # Pool sizes for every realistic selection
    print(f'{len(parsed)} rows\n')
    print(f'{"selection":22}' + ''.join(f'{lvl + " q/d":>16}' for lvl in LEVELS))
    for name, (identities, topics) in SCENARIOS.items():
        line = f'{name:22}'
        for level in LEVELS:
            qs = sum(1 for r, g in parsed if r['type'] == 'question' and r['category'] == 'spicy'
                     and r['level'] == level and eligible(g, identities, topics))
            ds = {t: sum(1 for r, g in parsed if r['type'] == 'dare' and r['level'] == level
                         and (r['tier'] == t or level != 'unhinged') and eligible(g, identities, topics))
                  for t in (TIERS if level == 'unhinged' else ['x'])}
            fewest = min(ds.values())
            line += f'{qs:>10}/{fewest:<4}  '
            if qs < 10:
                warnings.append(f'{name} at {level}: only {qs} spicy questions')
            if fewest < 3:
                warnings.append(f'{name} at {level}: only {fewest} dares in the thinnest tier (need 3 distinct)')
        print(line)
        for deck in ('cringe', 'party', 'wholesome'):
            count = sum(1 for r, g in parsed if r['category'] == deck and eligible(g, identities, topics))
            if count < 10:
                warnings.append(f'{name}: only {count} {deck} questions')

    print()
    for message in warnings:
        print('WARN ', message)
    for message in errors:
        print('ERROR', message)
    print(f'\n{len(errors)} errors, {len(warnings)} warnings')
    return 1 if errors else 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
