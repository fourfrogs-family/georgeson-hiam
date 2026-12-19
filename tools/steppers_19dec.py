#!/usr/bin/env python3
"""Wheel bar (Halley 19 Dec, "padding is off ... different for each navigation"): Depth uses the same stepper pattern as
Explore patterns: small caps caption above the value, same width, padding and arrow cells. Patches wheel-card.js."""
import sys
MARK = 'STEPPERS-19DEC'
ANCHOR = "    '@media (max-width:700px){#wh-bar div.lens-pick{margin-right:0;padding-right:0;border-right:0}}',\n"
ADD = r"""    // STEPPERS-19DEC (Halley 19 Dec): Depth is the same stepper as Explore patterns: caption above the value, same width and padding
    'html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{flex-direction:column!important;align-items:flex-start!important;justify-content:center!important;gap:3px!important;padding:0 6px 0 28px!important}',
    'html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box>label{margin:0!important;font:600 10px/1 Inter,system-ui,sans-serif!important;letter-spacing:.08em!important;text-transform:uppercase!important;color:#6a5f6d!important}',
    'html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box>#gen-select{width:100%!important;height:auto!important;padding:0!important;font:600 13px/1.2 Inter,system-ui,sans-serif!important;color:#2a1a2c!important}',
    '@media (min-width:641px){html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{width:218px!important}}',
    '@media (min-width:1200px){html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{width:262px!important}}',
    '@media (max-width:640px){html body:not(#ff-x):not(#ff-y) #wh-bar .lens-pick{display:flex!important;width:100%!important;max-width:100%!important;box-sizing:border-box!important}html body:not(#ff-x):not(#ff-y) #wh-bar .lens-pick>#lens-btn,html body:not(#ff-x):not(#ff-y) #wh-bar span.lens-pick>.whb-box{flex:1 1 0!important;width:auto!important;min-width:0!important;max-width:none!important}}',
"""
def main(p, check):
    s = open(p, encoding='utf-8').read(); o = s
    if MARK not in s:
        assert s.count(ANCHOR) == 1, 'anchor'
        s = s.replace(ANCHOR, ANCHOR + ADD, 1)
    if check: print(p, 'OK' if s == o else 'would change'); return
    if s != o: open(p, 'w', encoding='utf-8').write(s); print(p, 'updated')
    else: print(p, 'unchanged')
if __name__ == '__main__':
    for a in [x for x in sys.argv[1:] if x != '--check']: main(a, '--check' in sys.argv)
