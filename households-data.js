/* One household on the Wheel (Council review, Halley 19 Dec 2026): households the Research Desk has verified from the
   census page itself (C8, /mnt/project-files/research-desk/verification-households-wheel-19dec.md). Only verified
   households, and only public people who are not living, may be listed. Others in the household who are not Wheel
   people are left out. Two households at one address stay two entries. wheel-patterns.js reads this;
   tools/wheel_patterns_19dec.py loads it. */
window.FF_HOUSEHOLDS = [
  { label: '1930 Helvetia: Elmer and Bessie', verified: true, pids: ['P138', 'P139'],
    source: '1930 US census, Helvetia Twp., Waupaca Co., Wisconsin, ED 68-16, sheet 1A, dwelling 10, family 10, lines 41–44' },
  { label: '1930 Helvetia: Clitus and Mary', verified: true, pids: ['P008', 'P009'],
    source: '1930 US census, Helvetia Twp., Waupaca Co., Wisconsin, ED 68-16, sheet 1A, dwelling 10, family 11, lines 45–46' }
];
