#!/usr/bin/env python3
"""Add tools to the list by hand (tools that are not from the WhatsApp chats).

  python3 -I scripts/data_pipeline/add_tool.py add "<Tool Name>" --company <url> [--product <url>] [--pricing <url>] \\
          --source "Claude WebSearch; Tavily" --main "<Main category>" --tags "<Main category>; <tag>; ..."
  python3 -I scripts/data_pipeline/add_tool.py next               # the pages still to fetch, as one JSON list
  python3 -I scripts/data_pipeline/add_tool.py ingest <file|id>   # save the fetched pages (result file or tavily request_id)
  python3 -I scripts/data_pipeline/add_tool.py finish             # merge, apply, build the site, then check nothing else changed

The usual round for one or several tools:
  1. `add` once per tool (the URLs must come from search results, see documentation/conventions.md).
  2. `next` prints the URLs to fetch. Fetch them with tavily_extract (markdown, basic depth) in one call.
  3. `ingest` the result. It saves the pages, plans the pricing pages that weren't known yet, and says what's next.
     Repeat 2-3 until `next` says everything is fetched.
  4. `finish`.

`add` writes the new row into the three CSVs (in alphabetical order) and plans the page fetch with
fetch_pages.py, which only ever adds new batches. Nothing is fetched from the web by this script:
tavily_extract is an MCP tool, so a Claude Code session makes the call. See documentation/adding-a-tool.md.
"""
import argparse
import csv
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))   # -I leaves the script folder out of the import path
import categories     # noqa: E402  (MAIN_CATEGORIES, TAGS)
import fetch_pages    # noqa: E402  (plans, ingest, merge)

WORKING = ROOT / 'output/combined_tools_enriched.csv'
BASELINE = ROOT / 'data/combined_tools.csv'
CATEGORIES = ROOT / 'data/tool_categories.csv'
SOURCES = {'Chat', 'Claude WebSearch', 'Tavily'}
WEB_CHECKS = {'found', 'found (retry)', 'needs review', 'not found'}
SEP = '; '


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def write(path, fields, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def key(name):
    return re.sub(r'[^a-z0-9]', '', name.casefold())


def insert_sorted(path, row):
    fields, rows = read(path)
    unknown = set(row) - set(fields)
    if unknown:
        sys.exit(f'{path.name} has no column(s) {", ".join(unknown)}')
    i = next((k for k, r in enumerate(rows) if r['Tool Name'].casefold() > row['Tool Name'].casefold()), len(rows))
    rows.insert(i, {c: row.get(c, '') for c in fields})
    write(path, fields, rows)
    return len(rows)


def clean_url(url, what):
    url = url.strip()
    p = urlparse(url if '://' in url else 'https://' + url)
    if p.scheme not in ('http', 'https') or '.' not in p.netloc:
        sys.exit(f'--{what}: "{url}" is not a web address')
    return p


# ---------- add ----------

def cmd_add(a):
    name = a.name.strip()
    _, rows = read(WORKING)
    same = [r['Tool Name'] for r in rows if key(r['Tool Name']) == key(name)]
    if same:
        sys.exit(f'Not added: "{same[0]}" is already in the list.')
    k = key(name)
    similar = [r['Tool Name'] for r in rows if len(k) >= 4 and (k in key(r['Tool Name']) or key(r['Tool Name']) in k and len(key(r['Tool Name'])) >= 4)]

    # URLs. Company URL is the root domain, written https://domain without www (data-dictionary.md).
    c = clean_url(a.company, 'company')
    company = 'https://' + c.netloc.lower().removeprefix('www.')
    if company != a.company.strip().rstrip('/'):
        print(f'note: Company URL written as {company}')
    product = clean_url(a.product, 'product').geturl() if a.product else ''
    pricing = clean_url(a.pricing, 'pricing').geturl() if a.pricing else ''
    if product and fetch_pages.norm(product) == fetch_pages.norm(company):
        product = ''   # blank means "the homepage is the product"

    sources = [s.strip() for s in a.source.split(';') if s.strip()]
    if not sources or set(sources) - SOURCES:
        sys.exit(f'--source must be one or more of {", ".join(sorted(SOURCES))}, joined by "; "')
    if a.web_check not in WEB_CHECKS:
        sys.exit(f'--web-check must be one of: {", ".join(sorted(WEB_CHECKS))}')

    # Categories, with the same rules as categories.py check.
    tags = [t.strip() for t in a.tags.split(';') if t.strip()]
    if a.main not in categories.MAIN_CATEGORIES:
        sys.exit(f'--main "{a.main}" is not an allowed main category. Allowed: {", ".join(categories.MAIN_CATEGORIES)}')
    if not tags or tags[0] != a.main:
        tags = [a.main] + [t for t in tags if t != a.main]
        print(f'note: tags start with the main category: {SEP.join(tags)}')
    bad = [t for t in tags if t not in categories.TAGS]
    if bad:
        sys.exit(f'Not added: unknown tag(s) {", ".join(bad)}. Use a tag from TAGS in scripts/data_pipeline/categories.py, '
                 'or add it there first.')
    if len(set(tags)) != len(tags):
        sys.exit('Not added: a tag is listed twice.')

    uid = str(uuid.uuid4())
    insert_sorted(WORKING, {
        'UUID': uid, 'Tool Name': name, 'Main category': a.main, 'Tags': SEP.join(tags),
        'URL (chat)': a.chat_url or '', 'Company URL': company, 'Product URL': product,
        'URL source': SEP.join(sources), 'Web check': a.web_check,
    })
    insert_sorted(BASELINE, {'UUID': uid, 'Tool Name': name, 'URL (chat)': a.chat_url or ''})
    n = insert_sorted(CATEGORIES, {'UUID': uid, 'Tool Name': name, 'Main category': a.main, 'Tags': SEP.join(tags)})
    print(f'added {name} ({uid}), now {n} tools')
    if similar:
        print(f'check: similar names already in the list: {", ".join(similar)}')

    fetch_pages.cmd_plan()
    if pricing:   # known pricing page: plan it now, so it can be fetched together with the homepage
        fetch_pages.save_plan('pricing', [{'uuid': uid, 'tool': name, 'kind': 'pricing', 'url': pricing, 'how': 'known'}])
    print('\nWhen all tools are added, run: python3 -I scripts/data_pipeline/add_tool.py next')


# ---------- next / ingest ----------

def pending_batches():
    return [(stage, b) for stage in ('company', 'pricing') for b in fetch_pages.pending(stage)]


def batch_urls(stage, b):
    p = fetch_pages.load_plan(stage)
    return [p['units'][i]['url'] for i in p['batches'][b]]


def cmd_next(_=None):
    todo = pending_batches()
    if not any(stage == 'company' for stage, _ in todo):
        # Homepages are all saved: plan the pricing pages of new tools that have none yet
        # (a pricing link on the homepage, else <domain>/pricing). Old tools are never retried.
        with open(os.devnull, 'w') as quiet:
            out, sys.stdout = sys.stdout, quiet
            try:
                fetch_pages.cmd_pricing_plan()
            finally:
                sys.stdout = out
        todo = pending_batches()
    if not todo:
        print('Everything is fetched. Run: python3 -I scripts/data_pipeline/add_tool.py finish')
        return
    urls = []
    for stage, b in todo:
        for u in batch_urls(stage, b):
            if fetch_pages.norm(u) not in {fetch_pages.norm(x) for x in urls}:
                urls.append(u)
    print('Batches to fetch: ' + ', '.join(f'{s} {b}' for s, b in todo))
    print('Fetch these with tavily_extract (format markdown, extract_depth basic), all in one call:')
    print(json.dumps(urls))
    print('Then run: python3 -I scripts/data_pipeline/add_tool.py ingest <result file, or the request_id of the result>')


def from_session_log(request_id):
    """Find a tavily_extract result shown inline in a Claude Code session, by its request_id."""
    projects = Path.home() / '.claude/projects'
    here = projects / re.sub(r'[^A-Za-z0-9]', '-', str(ROOT))
    logs = sorted(glob.glob(str(here / '*.jsonl')), key=os.path.getmtime, reverse=True)

    def strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)

    for log in logs:
        with open(log, encoding='utf-8') as f:
            for line in f:
                if request_id not in line:
                    continue
                for s in strings(json.loads(line)):
                    if s.lstrip().startswith('{') and request_id in s and '"results"' in s:
                        try:
                            return json.loads(s)
                        except ValueError:
                            pass
    sys.exit(f'No tavily_extract result with request_id {request_id} found in the session logs of this project.')


def cmd_ingest(a):
    if os.path.exists(a.result):
        data = json.load(open(a.result, encoding='utf-8'))
    elif re.fullmatch(r'[0-9a-f-]{20,}', a.result):
        data = from_session_log(a.result)
    else:
        sys.exit(f'"{a.result}" is neither a file nor a request_id')
    got = {fetch_pages.norm(r['url']) for r in data.get('results', []) + data.get('failed_results', [])}
    tmp = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8')
    json.dump(data, tmp)
    tmp.close()
    try:
        done = 0
        for stage, b in pending_batches():
            want = {fetch_pages.norm(u) for u in batch_urls(stage, b)}
            # a redirect can change the URL a little, so match on the start like fetch_pages ingest does
            if any(any(g.startswith(w) or w.startswith(g) for g in got) for w in want):
                fetch_pages.cmd_ingest(stage, b, tmp.name)
                done += 1
        if not done:
            sys.exit('None of the URLs in this result belong to a batch still to fetch. Run `next` to see them.')
    finally:
        os.unlink(tmp.name)
    print()
    cmd_next()


# ---------- finish ----------

def run(*script_args):
    r = subprocess.run([sys.executable, '-I', *script_args], cwd=ROOT, capture_output=True, text=True)
    print(f'$ {" ".join(script_args)}\n  ' + (r.stdout.strip() + r.stderr.strip()).replace('\n', '\n  '))
    if r.returncode:
        sys.exit(f'Stopped: {script_args[0]} failed.')


def git_head_rows(path):
    r = subprocess.run(['git', 'show', f'HEAD:{path.relative_to(ROOT)}'], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        return None
    return {row['UUID']: row for row in csv.DictReader(r.stdout.splitlines())}


def cmd_finish(_=None):
    todo = pending_batches()
    if todo:
        sys.exit('Not finished: pages still to fetch (' + ', '.join(f'{s} {b}' for s, b in todo) + '). Run `next`.')
    run('scripts/data_pipeline/fetch_pages.py', 'merge')
    run('scripts/data_pipeline/pricing_flags.py', 'apply')
    run('scripts/data_pipeline/categories.py', 'apply')
    run('scripts/website/build_site.py')

    problems = []
    _, work = read(WORKING)
    uuids = [r['UUID'] for r in work]
    for path in (BASELINE, CATEGORIES):
        other = [r['UUID'] for r in read(path)[1]]
        if other != uuids:
            problems.append(f'{path.relative_to(ROOT)} does not have the same UUIDs in the same order as the working CSV')
    if len(set(uuids)) != len(uuids):
        problems.append('duplicate UUIDs in the working CSV')

    head = git_head_rows(WORKING)
    new = [r for r in work if head is not None and r['UUID'] not in head]
    if head is None:
        print('\ncheck skipped: could not read the last commit with git')
    else:
        changed = [r['Tool Name'] for r in work if r['UUID'] in head and r != head[r['UUID']]]
        gone = [row['Tool Name'] for u, row in head.items() if u not in set(uuids)]
        if changed:
            problems.append(f'rows changed since the last commit that were not added now: {", ".join(changed)}')
        if gone:
            problems.append(f'rows removed since the last commit: {", ".join(gone)}')

    print(f'\n{len(work)} tools. New since the last commit: {len(new)}')
    for r in new:
        print(f'\n  {r["Tool Name"]}  ({r["UUID"]})')
        for col in ('Main category', 'Tags', 'Company URL', 'Product URL', 'Pricing URL', 'Fetch check',
                    'Has freemium', 'Has trial', 'For manual review'):
            print(f'    {col + ":":<19}{r[col] or "-"}')
    if problems:
        print('\nPROBLEMS:\n  ' + '\n  '.join(problems))
        sys.exit(1)
    print('\nAll checks passed. Next: add the tools to documentation/data-decisions.md, update the counts in NextSteps.md, run '
          'node scripts/website/site_test.mjs, then commit.')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('add', help='add one tool to the three CSVs and plan its pages')
    p.add_argument('name')
    p.add_argument('--company', required=True, help='vendor homepage (root domain)')
    p.add_argument('--product', help='dedicated product page, if there is one')
    p.add_argument('--pricing', help="the vendor's pricing page, if one showed up in the results")
    p.add_argument('--chat-url', help='only if someone posted a link in the chat')
    p.add_argument('--source', required=True, help='where the URLs came from, e.g. "Claude WebSearch; Tavily"')
    p.add_argument('--web-check', default='found', help='found (default), found (retry), needs review, not found')
    p.add_argument('--main', required=True, help='main category')
    p.add_argument('--tags', required=True, help='tags joined by "; ", starting with the main category')
    p.set_defaults(fn=cmd_add)
    sub.add_parser('next', help='print the pages still to fetch').set_defaults(fn=cmd_next)
    p = sub.add_parser('ingest', help='save fetched pages from a tavily_extract result')
    p.add_argument('result', help='result file, or the request_id of a result shown in this Claude Code session')
    p.set_defaults(fn=cmd_ingest)
    sub.add_parser('finish', help='merge, apply, build and check').set_defaults(fn=cmd_finish)
    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
