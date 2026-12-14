#!/usr/bin/env python3
"""Plain words on every page (Halley, 13 Dec 2026, 3:15 pm PT): "we will have to remove language like 'What is not
counted. Living people are left out.' since living people will be included, by choice. ... we are heavy handed in our
privacy explanations and our 'this is a guess' language on the site."

Visitor-facing page text only. Privacy itself does not change (living people stay hidden until they choose), and the
data, sources and proof ratings are untouched. Where a style needs explaining, one short neutral key entry stays
(the Timeline Key, the journey maps' line key). This removes:
  - privacy explanations on display pages ("Living people are left out", "Living relatives appear by name only");
  - "our best guess" / "only a guess" / "unproven until records are checked" / "not proven by a record" sentences
    where the dashed or dotted style, the yellow note or the Working theory styling already shows it;
  - the "Unproven (tree only)" / "Probable / Theory" label in front of StoryMap and Timeline cards (the dashed
    edge already says it; the Key explains the dash).
The contribution forms (Add a date, Share a photo) keep their consent wording: it tells the sharer what will happen.

Same file in harris-ledford-archive, georgeson-hiam and mustermann-vandersample; change all three together.
tools/visitor_text.py BANNED lists the removed phrases, so --check catches them if they come back.
Idempotent.  python3 tools/plain_words_13dec.py [--check]
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RULES = [
    # Across the ocean and Discoveries' crossings
    (r"Every crossing here comes from a family tree and no ship is named in a record, so each route and ship is our "
     r"best guess for its time, drawn dotted\.", "Dotted routes and ships are the usual ones for the time."),
    (r"Every crossing here comes from a family tree and no ship is named in a record, so each ship is our best guess "
     r"for its time\.", "Each ship is the usual kind for its time."),
    (r"otherwise the route and the ship are our best guess for the time, drawn dotted\.",
     "dotted lines show the usual route and ship for the time."),
    # journey map keys: one short neutral entry
    (r"Our best guess at the way\. Places are in order, not to scale", "Likely way. Places are in order, not to scale"),
    (r"Our best guess at the way", "Likely way"),
    (r">Our best guess<", ">Likely route<"),
    # Discoveries: the counting note and the yellow-note sentence
    (r"'<b>What is not counted\.</b> Living people are left out' \+ \(noB \? ', and ' \+ noB \+ ' of these ' \+ P\.length "
     r"\+ ' ancestors have no birth year yet, so they cannot appear in charts that need one\.' : '\.'\)",
     "(noB ? noB + ' of these ' + P.length + ' ancestors have no birth year yet, so they are not in charts that need one.' : '')"),
    (r"\s*A yellow note such as &ldquo;Place in our tree: probable&rdquo; means that one of the links between that person "
     r"and today's family is probable or unproven, not yet proven by a record\.", ""),
    # Archive home: the trust line about unproven links and living relatives
    (r"<p(?:\s[^>]*)?>(?:(?!</p>).)*?<span>Links between generations are unproven until records are checked\.(?:(?!</p>).)*?</p>", ""),
    # Mysteries: photo questions
    (r" That is only a guess until someone knows a face\.", ""),
    # Timeline Key (tools/timeline_key_13dec.py writes the same words for new pages)
    (r"<b>Dashed edge:</b> the move rests on a family tree or a best guess, not on a record\.", "<b>Dashed edge:</b> from a family tree."),
    (r"A dashed edge: the move rests on a family tree or a best guess, not on a record\.", "A dashed edge: from a family tree."),
    (r"<b>Family lore:</b> a story handed down in the family, not proven by a record\.", "<b>Family lore:</b> a story handed down in the family."),
    # StoryMap and Timeline cards: no status label in front (the dashed edge shows it)
    (r"const statusLabel = !isSolid \? \(arc\.statusLabel \|\| 'Probable / Theory'\) : '';", "const statusLabel = '';   // PLAIN-13DEC: the dashed edge shows it"),
    (r"category: tag\(m\.branch, isUncertain \? `\$\{statusText\} • \$\{m\.lines\}` : `Migration \(\$\{m\.lines\}\)`\)",
     "category: tag(m.branch, `Migration (${m.lines})`)"),
    # Whole family list: confidence label
    (r"guess: \['probable', 'Best guess'\]", "guess: ['probable', 'Probable']"),
    # Journey map keys (the page and its source, tools/historic_routes.json): the dashed line already says it
    (r"From a family tree, not yet proven by records", "From a family tree"),
    (r"A move not yet proven by records", "A likely move"),
    # StoryMap branch notes: never relative to the viewer (Halley, 13 Dec ~12 pm PT), no "not yet proven" tails
    (r"Grandpa Bud's side\. ", 'The family of Leonard Burt \\"Bud\\" Harris (1913 to 1998). '),
    (r"Grandma Margaret's side\. ", "The family of Margaret Eva Lunsford (1923 to 2005). "),
    (r"Papa Carl's side\. ", "The family of Carl Ledford (1934 to 2011). "),
    (r"Grandpa Walt's side\. ", 'The family of Walter \\"Walt\\" Mustermann (1919 to 2004). '),
    (r"Grandma June's side\. ", "The family of June Lefaux (1921 to 2016). "),
    (r"Grandpa Hank's side\. ", 'The family of Henry \\"Hank\\" Vandersample (1921 to 1998). '),
    (r"Grandma Rose's side\. ", "The family of Rose Tresample (1924 to 2011). "),
    (r"; those early stops are drawn but not yet proven\.", "."),
    (r"One Davidson grandmother's family goes back to the north of Ireland; that stop is drawn but not yet proven\.",
     "One Davidson line goes back to the north of Ireland."),
    (r"rest on John Carl Harris's family tree on Ancestry alone and are not yet proven:",
     "come from John Carl Harris's family tree on Ancestry:"),
    # Branch tooltips: the surnames only (as in the georgeson-hiam archive), no "Grandpa Bud" in front
    (r"\b(?:Grandpa|Grandma|Granny|Papa) [A-Z][a-z]+ • ", ""),
    (r'title="(?:Grandpa|Grandma|Granny|Papa) [A-Z][a-z]+: ', 'title="'),
    # a code comment that visitors don't see, kept accurate
    (r"\(research wins where they differ\)\. Living people are left out\. \*/", "(research wins where they differ). */"),
]

# Per-archive names for people that older text named by what one grandchild called them ("Grandpa Donald").
# Never relative to the viewer (Halley, 13 Dec ~12 pm PT): each becomes the person's own name, from the Wheel.
SITE_RULES = {
    'harris-ledford-archive': [
        (r"Granny Mildred's side\. ", "The family of Mildred Gibson (1936 to 2009). "),
        (r"\bPapa Carl\b", "Carl Ledford"),
        (r"\bGrandma Margaret\b", "Margaret Eva Lunsford"),
        (r"\bGranny Mildred\b", "Mildred Gibson"),
    ],
    'georgeson-hiam': [
        (r"\bGrandma Peggy\b", "Margaret Ann Berg, known as Peggy,"),
        (r"\bGrandpa Donald\b", "Donald Dean Georgeson"),
        (r"\bGrandma Marian\b", "Marian Rosenow"),
        (r"\bGrandpa Tom\b", "Thomas Duane Hiam"),
        (r"\bGrandma Margaret\b", "Margaret Ann Berg"),
    ],
}


def main():
    check = '--check' in sys.argv
    files = sorted(glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, '*.js'))
                   + glob.glob(os.path.join(ROOT, 'tools', 'historic_routes.json'))
                   + glob.glob(os.path.join(ROOT, 'site.json')))
    try:
        site = json.load(open(os.path.join(ROOT, 'site.json'), encoding='utf-8')).get('site', '')
    except (OSError, ValueError):
        site = ''
    rules = RULES + SITE_RULES.get(site, [])
    changed = []
    for f in files:
        s = open(f, encoding='utf-8').read()
        t = s
        for pat, rep in rules:
            t = re.sub(pat, rep, t, flags=re.S)
        if t != s:
            changed.append(os.path.basename(f))
            if not check:
                open(f, 'w', encoding='utf-8').write(t)
    if not changed:
        print('plain_words_13dec: all applied')
        return 0
    if check:
        print('plain_words_13dec: NOT applied in ' + ', '.join(changed))
        return 1
    print('plain_words_13dec: applied in ' + ', '.join(changed))
    return 0


if __name__ == '__main__':
    sys.exit(main())
