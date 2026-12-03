"""Crossings follow the usual route of their time where no record names the ports.
python3 -I apply_usual.py IN OUT [--trial]"""
import sys
s=open(sys.argv[1],encoding='utf-8').read()
def swap(old,new):
    global s
    if s.count(old)!=1: sys.exit('expected exactly one: '+old[:70])
    s=s.replace(old,new)
def between(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i)
    s=s[:i]+new+s[j:]

between("    const PORTS = {", "    const PORT_APPROACH = {", """    const PORTS = {
      'Hamburg': [53.545, 9.97], 'Bremen': [53.54, 8.58],
      'New York': [40.70, -74.02], 'Boston': [42.36, -71.04], 'Quebec': [46.81, -71.20],
      'Gothenburg': [57.70, 11.93], 'Hull': [53.74, -0.30], 'Liverpool': [53.41, -3.00], 'Dublin': [53.35, -6.20],
      'Leith': [55.98, -3.17], 'Glasgow': [55.86, -4.26], 'Bergen': [60.39, 5.32], 'Drammen': [59.74, 10.22], 'Le Havre': [49.49, 0.11], 'Antwerp': [51.23, 4.40], 'London': [51.505, 0.0]
    };
    // open-water waypoints from each port out to the lane, and from the lane in to each port
    const SEA_NORTH_SEA_DOWN = [[53.6, 4.6], [52.4, 3.2], [51.45, 1.95]];                       // off Holland to the Dover Strait
    const SEA_CHANNEL = [[51.0, 1.5], [50.6, 0.6], [50.2, -1.6], [49.7, -5.3]];                 // Dover Strait to the Lizard
    const SEA_HUMBER_IN = [[54.6, 1.8], [53.6, 0.4], [53.57, 0.1], [53.62, -0.08], [53.7, -0.24]];                                         // North Sea into the Humber
    const SEA_LIVERPOOL_OUT = [[53.52, -3.3], [53.55, -4.2], [53.5, -4.85], [52.9, -5.4], [52.0, -6.0], [51.4, -7.6], [51.0, -10.5]];   // round Anglesey, down St George's Channel
    const PORT_EXIT = {
      'Hamburg': [[53.57, 9.7], [53.72, 9.45], [53.88, 9.0], [53.9, 8.7], [54.0, 8.3], [53.95, 6.5]].concat(SEA_NORTH_SEA_DOWN, SEA_CHANNEL),
      'Bremen': [[53.62, 8.5], [53.85, 8.15], [53.97, 7.9], [53.95, 6.5]].concat(SEA_NORTH_SEA_DOWN, SEA_CHANNEL)
    };
    const fixed = (name) => [PORTS[name][0], PORTS[name][1], 1];
    // Whole European ends, port by port. "north" = round the north of Scotland to a higher lane.
    const EU_PATHS = {
      'Hamburg': { pts: [fixed('Hamburg')].concat(PORT_EXIT['Hamburg'], [[49.5, -10]]) },
      'Bremen': { pts: [fixed('Bremen')].concat(PORT_EXIT['Bremen'], [[49.5, -10]]) },
      'Antwerp': { pts: [fixed('Antwerp'), [51.35, 4.25], [51.4, 4.0], [51.35, 3.75], [51.42, 3.55], [51.45, 3.2], [51.3, 2.3]].concat(SEA_CHANNEL, [[49.5, -10]]) },
      'London': { pts: [fixed('London'), [51.48, 0.3], [51.5, 0.75], [51.5, 1.2], [51.42, 1.6], [51.15, 1.6]].concat(SEA_CHANNEL, [[49.5, -10]]) },
      // steamer to Hull, train to Liverpool, liner across
      'Gothenburg, Hull and Liverpool': { pts: [fixed('Gothenburg'), [57.67, 11.7], [57.85, 11.2], [58.05, 10.2], [57.75, 8.0], [56.6, 5.0]].concat(SEA_HUMBER_IN, [fixed('Hull'), fixed('Liverpool')], SEA_LIVERPOOL_OUT) },
      'Bergen, Hull and Liverpool': { pts: [fixed('Bergen'), [60.25, 5.2], [60.15, 5.05], [60.1, 4.7], [58.5, 3.5]].concat(SEA_HUMBER_IN, [fixed('Hull'), fixed('Liverpool')], SEA_LIVERPOOL_OUT) },
      'Dublin and Liverpool': { pts: [fixed('Dublin'), [53.35, -6.0], [53.5, -4.9], [53.55, -4.2], [53.52, -3.3], fixed('Liverpool')].concat(SEA_LIVERPOOL_OUT) },
      // documented for the Georgsens, 1863: steamer to Leith, across Scotland to Glasgow, out by the Clyde and the North Channel
      'Hamburg, Leith and Glasgow': { north: true, pts: [fixed('Hamburg'), [53.57, 9.7], [53.72, 9.45], [53.88, 9.0], [53.9, 8.7], [54.0, 8.3], [54.6, 6.5], [55.8, 1.5], [56.25, -2.0], [56.13, -2.8], [56.03, -3.1], [55.98, -3.17, 1], [55.86, -4.26, 1],
        [55.93, -4.5], [55.96, -4.75], [55.975, -4.88], [55.75, -4.98], [55.3, -5.1], [55.15, -5.5], [55.24, -5.95], [55.45, -6.5], [55.55, -7.5], [55.5, -9.0], [54.5, -13]] },
      // sailing ship from western Norway straight across, between Orkney and Shetland
      'Bergen': { north: true, pts: [fixed('Bergen'), [60.25, 5.2], [60.15, 5.05], [60.1, 4.7], [59.7, -1.8], [57.8, -12]] },
      'Drammen and Le Havre': { pts: [fixed('Drammen'), [59.6, 10.42], [59.45, 10.5], [59.2, 10.6], [58.9, 10.5], [58.2, 9.8], [57.9, 8.5], [57.4, 6.5], [54.5, 3.5], [52.4, 3.2], [51.45, 1.95], [51.0, 1.5], [50.4, 0.6], [49.75, 0.05],
        fixed('Le Havre'), [49.75, -0.3], [49.95, -1.6], [49.85, -2.6], [49.5, -5.5], [49.5, -10]] }
    };
""")
between("    const CROSSINGS = {", "    // Round each corner a little", """    // dep / arr: a record names the port. usual: no record yet, so the line follows the route most emigrants
    // from that place took in those years (eu = a key of EU_PATHS, arr = a port). Usual parts are drawn fainter.
    const USUAL_TAIL = ' Drawn fainter because no record confirms it yet.';
    const CROSSINGS = {
      'berg|Berg|27': { usual: { eu: 'Gothenburg, Hull and Liverpool', arr: 'New York' }, note: 'No passenger list found yet. The line follows the way most Swedish emigrants travelled in the 1880s: a steamer from Gothenburg to Hull, a train to Liverpool, and a liner to New York.' },
      'berg|Aronson|27': { usual: { eu: 'Gothenburg, Hull and Liverpool', arr: 'New York' }, note: 'No passenger list found yet. The line follows the way most Swedish emigrants travelled in the 1890s: a steamer from Gothenburg to Hull, a train to Liverpool, and a liner to New York.' },
      'berg|Zbytovsky|25': { dep: 'Hamburg', usual: { arr: 'New York' }, note: 'Sailed from Hamburg on 21 July 1875 (passenger list). The port of arrival is not yet documented; it was probably New York, where the Hamburg steamers ran.' },
      'georgeson|Georgeson|13': { dep: 'Hamburg', depPath: 'Hamburg, Leith and Glasgow', usual: { arr: 'Quebec' }, note: 'Sailed from Hamburg on 23 May 1863 on the steamship Best Bower to Leith, then crossed Scotland to Glasgow for the ocean ship (passenger list). The family’s own account says they landed at Quebec; the Hamburg list is printed “to New York”, and no arrival record has been found yet.' },
      'georgeson|DaileyGroup|11': { usual: { eu: 'Dublin and Liverpool', arr: 'New York' }, note: 'No passenger list found yet. The line follows the way most Irish emigrants travelled around 1850: across the Irish Sea to Liverpool, then a sailing ship to New York.' },
      'georgeson|DaileyGroup|12': { usual: { eu: 'Dublin and Liverpool', arr: 'New York' }, note: 'No passenger list found yet. The line follows the way most Irish emigrants travelled in the 1850s: across the Irish Sea to Liverpool, then a ship to New York.' },
      'georgeson|NewEngland|1': { arr: 'Boston', usual: { eu: 'London' }, note: 'The Loomis family sailed on the Susan and Ellen and arrived at Boston on 17 July 1638. The ship probably left London on 11 April.' },
      'rosenow|Rosenow|40': { dep: 'Bremen', arr: 'New York', note: 'Ernst Rosenow sailed from Bremen on the SS George Washington and landed at New York on 18 May 1925; Helmuth and Johanna sailed Bremen to New York in October 1923. Walter’s own passenger list is not yet found.' },
      'rosenow|RaimannGroup|40': { dep: 'Hamburg', arr: 'New York', note: 'Wilhelmine and Georg Dörfert sailed from Hamburg on the SS Resolute and arrived at New York on 16 October 1925. Jenny’s own passenger list is not yet found.' },
      'hiam|Hiam|52': { usual: { eu: 'Bergen', arr: 'Quebec' }, note: 'No passenger list found yet. The line follows the way nearly all Norwegian emigrants travelled in the 1850s: a sailing ship from Norway straight to Quebec, probably from Bergen, the port for Sogn.' },
      'hiam|Lee|51': { usual: { eu: 'Drammen and Le Havre', arr: 'New York' }, note: 'Ports not confirmed. A Le Havre to New York list of 22 August 1845 may be this family; it is held until the Nes register settles the year. The line follows that route, one many Norwegians took in the 1840s, perhaps starting from Drammen.' },
      'hiam|Moldrem|52': { usual: { eu: 'Bergen, Hull and Liverpool', arr: 'Quebec' }, note: 'No passenger list found yet. The line follows the way most Norwegians travelled by the mid-1870s: a steamer from Bergen to England, a train to Liverpool, and a liner to Quebec. They may have landed at New York instead.' },
      'hiam|WunderGroup|58': { arr: 'Quebec', via: [[46.50, -84.35]], usual: { eu: 'Antwerp' }, note: 'Arrived at Quebec on 13 August 1909 on the Lake Michigan and entered the United States at Sault Ste. Marie the next day. The ship probably sailed from Antwerp, its usual port that year.' }
    };

""")
swap("""      if (info.dep) {
        pts.push([PORTS[info.dep][0], PORTS[info.dep][1], 1]);
        PORT_EXIT[info.dep].forEach((p) => pts.push(p));
        pts.push([49.5, -10]);
      } else if (northern) {""","""      const usual = info.usual || {};
      const euPath = EU_PATHS[info.depPath || info.dep || usual.eu];
      const arrPort = info.arr || usual.arr;
      if (euPath) {
        euPath.pts.forEach((p) => pts.push(p));
      } else if (northern) {""")
swap("      pts.push(northern ? [53.5, -30] : [49.5, -30]);","      pts.push((euPath ? euPath.north : northern) ? [53.5, -30] : [49.5, -30]);")
swap("""      if (info.arr) {
        PORT_APPROACH[info.arr].forEach((p) => pts.push(p));
        pts.push([PORTS[info.arr][0], PORTS[info.arr][1], 1]);""","""      if (arrPort) {
        PORT_APPROACH[arrPort].forEach((p) => pts.push(p));
        pts.push([PORTS[arrPort][0], PORTS[arrPort][1], 1]);""")
swap("      if (!info.dep || !info.arr) note += ' The undocumented part is drawn along the usual North Atlantic shipping lane.';",
     "      if (!info.dep || !info.arr) note += (info.usual ? USUAL_TAIL : ' The undocumented part is drawn along the usual North Atlantic shipping lane.');")
if '--trial' in sys.argv:
    s=s.replace('<head>','<head>\n  <!-- TRIAL COPY of storymap.html (usual crossing routes). Not linked from the site. Delete once the change is live. -->',1)
open(sys.argv[2],'w',encoding='utf-8').write(s)
