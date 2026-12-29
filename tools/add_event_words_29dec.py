"""Add an event, not "Add a date" (Halley, 29 Dec 2026: "should it be add an event instead of Add a date?").
Identical in every archive. What a relative adds is an event (a birth, a wedding, a move); its date is one part of it.
Changes the words only, in the pages and in the builders that print them. The address (add-date.html), the form's
fields and what it sends do not change. Safe to run again; --check exits 1 if an old wording is left.
Run after home_album_14dec.py, then version_tags.py.
"""
import glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = [
    ('+ Add a date for ${state.d}', '+ Add an event for ${state.d}'),
    ('Every day offers to add a date for it', 'Every day offers to add an event for it'),
    ('>Add a missing family date<', '>Add a missing family event<'),
    ('or other date for this person">+ Add a date</a>', 'or other event for this person">+ Add an event</a>'),
    ('Only a date: <a href="add-date.html">Add a date</a>', 'Only an event: <a href="add-date.html">Add an event</a>'),
    ('<a class="fa-3x" href="add-date.html">or add a date</a>', '<a class="fa-3x" href="add-date.html">or add an event</a>'),
    ('">add a date</a></span>', '">add an event</a></span>'),
]
FORM = [   # add-date.html, and add.html which carries its share-preview words
    ('<title>Add a date:', '<title>Add an event:'),
    ('content="Add a date:', 'content="Add an event:'),
    ('marriage, death or other family date.', 'marriage, death or other family event.'),
    ('<h1>Add a date</h1>', '<h1>Add an event</h1>'),
    ('a move or another family date you know', 'a move or another family event you know'),
    ('</span>Whose date it is</legend>', '</span>Who it happened to</legend>'),
    ('Add the person whose date it is.', 'Add the person it happened to.'),
    ('and say whose date it is.', 'and say who it happened to.'),
    ('subject=Family%20date"', 'subject=Family%20event"'),
    ('Credit me for sharing this date', 'Credit me for sharing this event'),
    ('Add the date (practice)', 'Add the event (practice)'),
    ('Here is the date you would have added.', 'Here is the event you would have added.'),
    ('You can find the date under your contributions', 'You can find the event under your contributions'),
    ('Add another date', 'Add another event'),
    ("'Date received'", "'Event received'"),
    ('review the date before adding it', 'review the event before adding it'),
    ('choose Send date again', 'choose Send event again'),
    ("'Send date'", "'Send event'"),
]
TOOLS = [
    ('<a href="add-date.html">Add a missing family date</a>', '<a href="add-date.html">Add a missing family event</a>'),
    ('+ Add a date for ${state.d}', '+ Add an event for ${state.d}'),
    ('<a class="fa-3x" href="add-date.html">or add a date</a>', '<a class="fa-3x" href="add-date.html">or add an event</a>'),
    ('\\+ Add a date</a>)', '\\+ Add an event</a>)'),
    ('no "+ Add a date" link', 'no "+ Add an event" link'),
    ('or another family date you know"', 'or another family event you know"'),
    ('"Whose date it is"', '"Who it happened to"'),
]

if __name__ == '__main__':
    check, late = '--check' in sys.argv, []
    me = os.path.abspath(__file__)
    for path in sorted(glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'tools', '*.py')) + glob.glob(os.path.join(ROOT, 'tools', '*.json'))):
        if os.path.abspath(path) == me:
            continue
        name = os.path.basename(path)
        pairs = TOOLS if os.sep + 'tools' + os.sep in path else WORDS + (FORM if name in ('add-date.html', 'add.html') else [])
        old = new = open(path, encoding='utf-8').read()
        for a, b in pairs:
            new = new.replace(a, b)
        if new != old:
            late.append(name)
            if not check:
                open(path, 'w', encoding='utf-8').write(new)
    print('add_event_words:', ('OLD WORDS IN ' if check else 'written ') + ', '.join(late) if late else 'up to date')
    sys.exit(1 if late and check else 0)
