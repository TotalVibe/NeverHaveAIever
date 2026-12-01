#!/usr/bin/env python3
"""Save a dated copy of the live Google Sheet into design/backups/.

Usage:
    python3 tools/backup_content_bank.py

Refuses to save anything that does not look like the prompt sheet (for example a
Google sign-in page), and skips the save when nothing changed since the last backup.
"""
import csv
import datetime
import glob
import io
import os
import sys
import urllib.request

LIVE_URL = 'https://docs.google.com/spreadsheets/d/1dWzE_-l4m1GKSitoKVYqiNGwAW85TZj774YvJkSQe6o/export?format=csv'
HEADERS = ['type', 'category', 'level', 'tier', 'text', 'emoji',
           'boys', 'girls', 'lesbians', 'gays', 'couples', 'families', 'coworkers']
BACKUP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'design', 'backups')


def main():
    with urllib.request.urlopen(LIVE_URL, timeout=30) as response:
        content = response.read().decode('utf-8-sig')
    rows = list(csv.reader(io.StringIO(content, newline='')))
    if not rows or [h.strip() for h in rows[0]] != HEADERS:
        sys.exit('The download is not the prompt sheet (wrong headers). Nothing saved.')

    os.makedirs(BACKUP_DIR, exist_ok=True)
    previous = sorted(glob.glob(os.path.join(BACKUP_DIR, 'content-bank-*.csv')))
    if previous and open(previous[-1], encoding='utf-8', newline='').read() == content:
        print(f'No changes since {os.path.basename(previous[-1])}; nothing saved.')
        return
    name = f'content-bank-{datetime.date.today().isoformat()}.csv'
    with open(os.path.join(BACKUP_DIR, name), 'w', encoding='utf-8', newline='') as handle:
        handle.write(content)
    print(f'Saved {name} ({len(rows) - 1} rows).')


if __name__ == '__main__':
    main()
