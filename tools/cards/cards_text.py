"""The words on the Georgeson, Rosenow, Hiam and Berg family trading cards (13 Dec 2026, Chief Site Officer C7).

Retold in our own words, only from what this archive already publishes: the Wheel (wheel.html) and the
StoryMap's family stories (storymap.html, FAMILY_LORE). Rules, the same as Clint's deck: nobody living, no
earlier or later spouses' names, light on death and illness, no quotes from other members' trees, and no
family story stated as proven when the site calls it a story. [[P010|Walter]] in a back story becomes a link
to that person on the Wheel.

Each card: id, role (the word in the corner, like a player's position), branch, pid (the Wheel person, or None),
name, years (None = from the Wheel), photo (file in the site's picture folder, or None for a drawn stand-in),
art (stand-in drawing key in cards.html), fun (front line), back (story), stats (label, value) and src (one
short source line). Stats "Farthest from first known place" is worked out by build_cards.py.
"""

BRANCHES = {'georgeson': ('Georgeson', '#3B5B8C'), 'rosenow': ('Rosenow', '#7A3E5C'),
            'hiam': ('Hiam', '#2E5E4E'), 'berg': ('Berg', '#8C5A2B')}

BRANCH_CARDS = {
    'georgeson': {'fun': 'From Danish islands and Vermont hill towns to the farms around Waupaca.'},
    'rosenow': {'fun': 'From Prussia and Bohemia to Chicago and central Wisconsin.'},
    'hiam': {'fun': 'From Norway’s fjords and the Volga to the Dakota prairie.'},
    'berg': {'fun': 'From Moravia and Germany to Minnesota farm country.'},
}

CARDS = [
    # ---------------- Georgeson ----------------
    dict(id='johan', role='Dancer', branch='georgeson', pid='P142', name='Johan Frederik Georgsen',
         photo=None, art='notes',
         fun='Danced the first waltz at his own 60th anniversary. He was 88.',
         back='Johan married [[P143|Gjertrud Hansdatter]] at Sønder Alslev on Falster in 1842. In the spring of 1863 they '
              'sailed for America with most of their children, by way of Quebec, Detroit and a year in Racine, then bought a '
              'farm four miles north of Waupaca. In May 1902 Waupaca kept their 60th wedding anniversary at the Danes Home '
              'Hall, and Johan led off the first waltz.',
         stats=[('Born', 'Radsted, Lolland'), ('Sailed', 'Spring 1863'), ('First waltz', 'Age 88, May 1902')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='kate', role='Emigrant', branch='georgeson', pid='P141', name='Kirsten “Kate” Rasmussen',
         photo='img-gmg7h8xc40.jpg', photo_doc='img-pgcdxukk3z.jpg',
         fun='Signed up to emigrate at sixteen, and lived to 94.',
         back='Kirsten was sixteen when she registered to leave Denmark in April 1873, giving Nysted as her last home. She married '
              '[[P140|Lars Georgsen]], and in the 1910 census she was the mother of eleven children, all '
              'of them living. She kept her 90th birthday in Pasadena, California, and was brought home to Waupaca’s '
              'Lakeside Cemetery.',
         stats=[('Known as', 'Kate'), ('Left Denmark', 'Age 16, 1873'), ('Children', '11 living in 1910'), ('Lived to', '94')],
         src='From the StoryMap’s family stories.'),
    dict(id='edward', role='Old-timer', branch='georgeson', pid='P028', name='Edward Dailey',
         photo=None, art='paper',
         fun='The newspapers said he was 108. The census takers weren’t so sure.',
         back='The papers said Edward came from Ireland to Milwaukee in 1840 and worked for some years on a farm near '
              'Wisconsin Rapids. In 1862 he married in St. John’s Cathedral in Milwaukee. When he died in 1931 the headline '
              'read “Waupaca Farmer Dies, Age of 108”. The censuses point to about 101 or 102, and his gravestone says 1823.',
         stats=[('Born', 'Ireland'), ('Married', 'St. John’s Cathedral, 1862'), ('Age in the paper', '108'), ('Age by the census', 'About 101')],
         src='From the StoryMap’s family stories.'),
    dict(id='joab', role='Ranger', branch='georgeson', pid='P080', name='Col. Joab Hoisington',
         photo=None, art='barn',
         fun='Built a forty-foot barn that stood for a hundred years.',
         back='Joab was born in Farmington, Connecticut, in 1736, and at 21 he marched to relieve Fort William Henry in the '
              'French and Indian War. He founded Woodstock, Vermont, and near his log cabin he put up a sawmill and a '
              '“forty foot barn”, said to be the first framed building in town. It stood until 1877. He commanded Rangers in '
              'the Revolution, and after he died in 1777 his widow [[P081|Mary]] and their son [[P076|Isaac]] built the first '
              'framed house on Woodstock’s Common.',
         stats=[('Marched', 'Fort William Henry, 1757'), ('Founded', 'Woodstock, Vermont'), ('Barn', 'Forty feet, stood to 1877')],
         src='From the Wheel and the StoryMap’s family stories.'),
    # ---------------- Rosenow ----------------
    dict(id='jenny', role='Bride', branch='rosenow', pid='P011', name='Johanna “Jenny” Raymann',
         photo='img-bfzztauhx7.jpg',
         fun='Got married on her nineteenth birthday.',
         back='Jenny was born in Weißwasser, Germany, on 30 June 1909, the daughter of [[P020|Wilhelmine Rajman]]. In Chicago '
              'on 30 June 1928, her 19th birthday, she married the machinist [[P010|Walter Rosenow]]. They later made their '
              'home in central Wisconsin.',
         stats=[('Known as', 'Jenny'), ('Born', 'Weißwasser, 30 June 1909'), ('Wedding', '30 June 1928, her birthday')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='jan', role='Father', branch='rosenow', pid='P034', name='Jan Antonín Raimann',
         photo='img-7ktw4cn2pq.jpg',
         fun='Signed his daughter’s last school report card.',
         back='Jan was baptized in Radnice, Bohemia, in 1846, a son of the tinsmith [[P056|František Raimann]]. He married '
              '[[P035|Marie Bolehovská]] there in 1869. In 1899 he signed the report card that closed his daughter '
              '[[P020|Wilhelmine]]’s eighth and last year at the Radnice girls’ school, made out to “Rajmanová Vilema”. His '
              'portrait and Marie’s are named on the backs.',
         stats=[('Baptized', 'Radnice, 1846'), ('Married', 'Radnice, 1869'), ('Signed', 'A report card, 1899')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='frantisek', role='Tinsmith', branch='rosenow', pid='P056', name='František Raimann',
         photo=None, art='pan',
         fun='Walked into Radnice as a travelling tinsmith, and stayed.',
         back='František was born in Police nad Metují, about 125 miles from Radnice. He probably came as a journeyman '
              'tinsmith, as young craftsmen often travelled, and in January 1841 he married Marie Plechatá in Radnice. They '
              'had seven known children. The priest who baptized their son in 1852 wrote down both parents’ birth dates, a '
              'gift to anyone tracing the family.',
         stats=[('Trade', 'Master tinsmith'), ('Married', '26 January 1841'), ('Children', '7 known')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='ernst', role='Late starter', branch='rosenow', pid='P018', name='Ernst Rosenow',
         photo=None, art='ship',
         fun='Crossed to America at 61.',
         back='Ernst’s father [[P032|Friedrich Wilhelm]] sailed for America in 1867, leaving young Ernst behind in Prussia. '
              'Ernst made the crossing himself at last, landing in New York on 18 May 1925 aboard the George Washington. Two '
              'years later in Chicago he declared his intention to become an American.',
         stats=[('Born', 'Fredersdorf, Uckermark'), ('Ship', 'George Washington, 1925'), ('Age at landing', '61')],
         src='From the StoryMap’s family stories.'),
    # ---------------- Hiam ----------------
    dict(id='george', role='Mule buyer', branch='hiam', pid='P021', name='George C. Hiam',
         photo=None, art='mules',
         fun='Made the Fargo paper for buying a team of mules.',
         back='George was born in Freeman Township, Wisconsin, above the Mississippi. Out on the North Dakota prairie, the '
              'Fairview column of The Fargo Forum noted on 19 March 1907 that George Hiam had bought a team of mules. Later '
              'he went north to Canada, and the 1926 census finds him farming in Eureka municipality, Alberta.',
         stats=[('In the paper', 'Fargo Forum, 19 March 1907'), ('Farmed in', 'North Dakota and Alberta')],
         src='From the StoryMap’s family stories.'),
    dict(id='henry', role='Traveller', branch='hiam', pid='P023', name='Henry Wunder',
         photo=None, art='ship',
         fun='Set out with four children and arrived with five.',
         back='Henry was a Volga German. In 1909 he and Marie left New Hussenbach in Russia with four children and one more on '
              'the way, and landed at Quebec that August. [[P013|Katherine]] was born on the journey, before the family '
              'reached North Dakota, where Henry farmed.',
         stats=[('From', 'New Hussenbach, Russia'), ('Landed', 'Quebec, August 1909'), ('Children', '4 set out, 5 arrived')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='tom', role='Homesteader', branch='hiam', pid='P038', name='Thomas Edward Lee',
         photo=None, art='wheat',
         fun='Tried Dakota Territory as a boy, then came home to Wisconsin.',
         back='In 1880 young Tom and his parents, [[P060|Tore]] and [[P061|Birgit Lee]], were farming in Richland '
              'County, Dakota Territory. By 1892 they were back in Wisconsin, where Tore’s death was registered in Freeman, Crawford County. In La Crosse in 1892 Tom '
              'married [[P039|Agnes Moldrem]], who worked in an overall factory, and the Hallingdal and Nordfjord lines '
              'became one.',
         stats=[('Detour', 'Dakota Territory, 1880'), ('Married', 'La Crosse, 1892'), ('Work', 'Day laborer, farmer')],
         src='From the Wheel and the StoryMap’s family stories.'),
    # ---------------- Berg ----------------
    dict(id='antonia', role='Pioneer', branch='berg', pid='P126', name='Antonia Doležalová',
         photo=None, art='church',
         fun='Her obituary called her one of the county’s pioneer settlers.',
         back='Antonia was born in Věcov, Moravia, and came to Minnesota in 1875 with her husband and five children. After '
              'thirty years as a widow among her daughters’ families, she was buried from the Zoar Moravian Church in 1914, '
              'aged 90. Her obituary got her sailing date wrong: the Hamburg passenger list says 21 July, so the paper was '
              'probably working from memory.',
         stats=[('Born', 'Věcov, Moravia'), ('Sailed', 'Hamburg, July 1875'), ('Lived to', '90')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='john-z', role='Father', branch='berg', pid='P046', name='John Zbytovsky',
         photo=None, art='ztag',
         fun='One of his sons kept the family name as a single letter: Z.',
         back='John was born in Jimramov, Moravia, came to America in 1875 and married [[P047|Mary Mareš]] in St. Paul. He '
              'farmed at Beroun, Minnesota, the home his son William gave when he came back from France in 1919. Their '
              'youngest son married in Spokane in 1936 as James Z. Marsh, taking his mother’s maiden name as it sounds in '
              'English and keeping Zbytovsky as the Z.',
         stats=[('Born', 'Jimramov, Moravia'), ('Farm', 'Beroun, Minnesota'), ('Name kept as', 'Z')],
         src='From the Wheel and the StoryMap’s family stories.'),
    dict(id='frank-z', role='Farmer', branch='berg', pid='P026', name='Frank Zbytovsky',
         photo=None, art='mailbox',
         fun='Registered for the “Old Man’s Draft” at 53.',
         back='Frank was born in McLeod County, Minnesota, on 2 July 1888, a son of [[P046|John Zbytovsky]]. In 1942, '
              'farming near Doyon, North Dakota, he had to register in the “Old Man’s Draft”, which took the names of men '
              'too old to fight. For the person who would always know his address, he named the Doyon postmaster.',
         stats=[('Born', '2 July 1888'), ('Registered', '1942, age 53'), ('Always knew his address', 'The Doyon postmaster')],
         src='From the StoryMap’s family stories.'),
    dict(id='julius', role='Big family', branch='berg', pid='P048', name='Julius Jung',
         photo=None, art='house',
         fun='Twelve children on forty acres, and all twelve living.',
         back='Julius came to America in 1882 and married in McLeod County two years later. On their 40-acre farm in Belle '
              'River Township, Minnesota, he and Maria raised twelve children, and in 1910 all twelve were living. Their '
              'daughter Minnie grew up there and married [[P026|Frank Zbytovsky]].',
         stats=[('Came over', '1882'), ('Farm', '40 acres, Belle River Township'), ('Children', '12, all living in 1910')],
         src='From the Wheel and the StoryMap’s family stories.'),
]

# The last pocket of a short deck invites a story (Halley, 4 Dec 2026, Clint's Gibson deck). No deck here is short yet.
ADD_STORY = {}
