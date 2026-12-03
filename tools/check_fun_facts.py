"""Check the fun facts on the Discoveries front page, for all branches and each branch alone.

Rules it checks (owner, 3 Dec 2026):
  - the big number moves around: no two single-digit numbers in a row before the 3, 2, 1, 0 finale;
  - the fact just before the finale is 10 or more;
  - each choice of branches has at least as many big-number facts (10+) as single-digit ones,
    so the alternation holds. When a branch falls short, add story facts that use a year or an age
    the story itself states (tools/build_discoveries.py, STORY_FACTS).
It prints the run of numbers for each choice and FAIL lines. It changes nothing.

Run from the repo root after tools/build_discoveries.py:
    python3 tools/check_fun_facts.py
Needs Python Playwright and Google Chrome at /usr/bin/google-chrome. The page's own libraries are not
needed for the fact card, so it works offline.
"""
import asyncio, os, re
from playwright.async_api import async_playwright

PAGE = 'file://' + os.path.abspath('discoveries.html')


async def run(pg, q):
    await pg.goto(PAGE + q)
    await pg.wait_for_timeout(700)
    ns = []
    for _ in range(400):
        lab = await pg.get_attribute('#num-fact .slot', 'aria-label')
        ns.append(int(re.sub(r'\D', '', lab)))
        if lab == '0':
            break
        await pg.click('#fact-next')
        await pg.wait_for_timeout(10)
    return ns


async def main():
    branches = []
    src = open('discoveries.html', encoding='utf-8').read()
    m = re.search(r"var BR = \[(.*?)\];", src, re.S)
    if m:
        branches = re.findall(r"\['(\w+)'", m.group(1))
    fails = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        for q in [''] + ['?branch=' + x for x in branches]:
            ns = await run(pg, q)
            body = ns[:-4] if ns[-4:] == [3, 2, 1, 0] else ns
            big = sum(1 for n in body if n >= 10)
            small = len(body) - big
            print(q or 'all branches', '| %d facts, %d big, %d single-digit' % (len(body), big, small))
            print('   ', ' '.join(map(str, ns)))
            for i in range(1, len(body)):
                if body[i] < 10 and body[i - 1] < 10:
                    print('    FAIL: two single digits in a row:', body[i - 1], body[i]); fails += 1
            if body and body[-1] < 10:
                print('    FAIL: the fact before the finale is a single digit'); fails += 1
            if small > big:
                print('    FAIL: more single-digit facts than big ones; add big-number facts for this choice'); fails += 1
        await b.close()
    print('OK' if not fails else '%d problem(s)' % fails)

asyncio.run(main())
