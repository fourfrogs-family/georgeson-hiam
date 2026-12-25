#!/usr/bin/env python3
"""Captions follow the place-names rule (Halley 13 Dec 2026: one place = town + state or country), 25 Dec 2026.
Halley, 25 Dec: "why is new jersey listed here and not elsewhere? where are we providing too much information or not enough?"
Same file in all three archives; each archive's own edits are below. The sheet's Display caption was edited first
(same words); this brings the built pages in line until the next rebuild. Idempotent; --check exits 1 if anything would change.
- Too much: town, county and state -> town and state (the county is dropped). Kept where two places share the name
  (Hopewell Township, New Jersey: one in Cumberland County, one in Mercer).
- Too little: the first mention of a county, township or city with no state anywhere in the caption gets its state.
"""
import sys, os, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCH = ROOT.name
EDITS = {
 "harris-ledford-archive": [
  [
   "11th Ward, Cincinnati. Three improved acres, one horse and 150 bushels of Indian corn.",
   "11th Ward, Cincinnati, Ohio. Three improved acres, one horse and 150 bushels of Indian corn."
  ],
  [
   "At the Frontier Nursing Service outpost on Red Bird in Clay County, which he helped build.",
   "At the Frontier Nursing Service outpost on Red Bird in Clay County, Kentucky, which he helped build."
  ],
  [
   "Big Creek, Clay County, Kentucky. Taylor, 39, a farmer, his wife Oda, 29, and eight children; Tommy is 20. Oda is too young to be the mother of the older children.",
   "Big Creek, Kentucky. Taylor, 39, a farmer, his wife Oda, 29, and eight children; Tommy is 20. Oda is too young to be the mother of the older children."
  ],
  [
   "Cincinnati, ward 26. Leonard S., 36, a dairyman, with Rose, their four children including Leonard, 6, and his widowed mother, written Sarah Trumber, 55, born in Illinois to English parents.",
   "Cincinnati, Ohio, ward 26. Leonard S., 36, a dairyman, with Rose, their four children including Leonard, 6, and his widowed mother, written Sarah Trumber, 55, born in Illinois to English parents."
  ],
  [
   "Manchester district, Clay County, Kentucky. The name is written Burnes. Perry A., 51, a farmer, Sarah, 42, and nine children; Franklin is two months old.",
   "Manchester district, Kentucky. The name is written Burnes. Perry A., 51, a farmer, Sarah, 42, and nine children; Franklin is two months old."
  ],
  [
   "Mill Creek Township, Hamilton County, Ohio. Deborah Harris, 37, married, died of childbed fever after eleven days of illness, in the year before 1 June 1860.",
   "Mill Creek Township, Ohio. Deborah Harris, 37, married, died of childbed fever after eleven days of illness, in the year before 1 June 1860."
  ],
  [
   "Mill Creek Township, Hamilton County, Ohio. Henry, a blacksmith born in Kentucky to German parents, his wife Elizabeth, their daughter Rosa, 16, and son Harry, 8.",
   "Mill Creek Township, Ohio. Henry, a blacksmith born in Kentucky to German parents, his wife Elizabeth, their daughter Rosa, 16, and son Harry, 8."
  ],
  [
   "Mill Creek Township, Hamilton County, Ohio. Leonard B., 37, a farmer with land valued at $10,000, and four children: Oscar, Winfield S., Sarah and four-month-old Mary. No wife is listed.",
   "Mill Creek Township, Ohio. Leonard B., 37, a farmer with land valued at $10,000, and four children: Oscar, Winfield S., Sarah and four-month-old Mary. No wife is listed."
  ],
  [
   "Mill Creek Township, Hamilton County, Ohio. Leonard, 27, a farmer born in Kansas, Rose, 25, their baby Bernice and a hired man.",
   "Mill Creek Township, Ohio. Leonard, 27, a farmer born in Kansas, Rose, 25, their baby Bernice and a hired man."
  ],
  [
   "North part of Mill Creek Township, Hamilton County, Ohio; post office Cumminsville. Leonard, 47, a farmer with land valued at $12,300, his wife Mary, 29, and eight children. Winfield is listed as Scott, 17, working on the farm. A woman written as Amelia Skillman, 53, born in New Jersey, lives with them.",
   "North part of Mill Creek Township, Ohio; post office Cumminsville. Leonard, 47, a farmer with land valued at $12,300, his wife Mary, 29, and eight children. Winfield is listed as Scott, 17, working on the farm. A woman written as Amelia Skillman, 53, born in New Jersey, lives with them."
  ],
  [
   "Of Hopewell Township, Cumberland County. Copied from the Silas Harris family history book.",
   "Of Hopewell Township, Cumberland County, New Jersey. Copied from the Silas Harris family history book."
  ],
  [
   "Spurgeon Precinct, Spokane County, Washington. S. D. L. Harris, a widow of 36 born in Illinois to English parents, is farming with her son Leonard S., 17, born in Kansas. Albert Trumbull is boarding with them.",
   "Spurgeon Precinct, Washington. S. D. L. Harris, a widow of 36 born in Illinois to English parents, is farming with her son Leonard S., 17, born in Kansas. Albert Trumbull is boarding with them."
  ],
  [
   "Thomas Ledford, 18, born 25 August 1900, of Annalee, Clay County, Kentucky, working in Hamilton, Ohio; a Gordon Avenue address in Hamilton is written at the foot. His nearest relative is Taylor Ledford of Clay County.",
   "Thomas Ledford, 18, born 25 August 1900, of Annalee, Kentucky, working in Hamilton, Ohio; a Gordon Avenue address in Hamilton is written at the foot. His nearest relative is Taylor Ledford of Clay County."
  ],
  [
   "Thomas Ledford, 41, of Big Creek, Clay County, Kentucky, working for himself. Mrs. Bertha Ledford is named as the person who will always know his address.",
   "Thomas Ledford, 41, of Big Creek, Kentucky, working for himself. Mrs. Bertha Ledford is named as the person who will always know his address."
  ],
  [
   "Winton Place, Hamilton County, Ohio. Leonard B., 56, a farmer, with his wife Mary S. and daughter Sarah. His father's birthplace is given as Kentucky and his mother's as Delaware.",
   "Winton Place, Ohio. Leonard B., 56, a farmer, with his wife Mary S. and daughter Sarah. His father's birthplace is given as Kentucky and his mother's as Delaware."
  ],
  [
   "Mill Creek Township, Hamilton County, Ohio. L. B. Harris, 76, a farmer, with Mary S. and eight grown children at home. His father's birthplace is given as Kentucky and his mother's as not known.",
   "Mill Creek Township, Ohio. L. B. Harris, 76, a farmer, with Mary S. and eight grown children at home. His father's birthplace is given as Kentucky and his mother's as not known."
  ],
  [
   "St. Clair Township, Butler County, Ohio. Leonard S., 66, a farmer, with Rose, 65, and their daughter Martha.",
   "St. Clair Township, Ohio. Leonard S., 66, a farmer, with Rose, 65, and their daughter Martha."
  ],
  [
   "St. Clair Township, Butler County, Ohio. Leonard B. Harris, 37, a farmer, and his wife Rose E., 41. The rows for their children are left off because they may be living.",
   "St. Clair Township, Ohio. Leonard B. Harris, 37, a farmer, and his wife Rose E., 41. The rows for their children are left off because they may be living."
  ],
  [
   "McKee, Jackson County, Kentucky. The bond for the marriage of Wm Lunsford and Susan Dickson, dated 7 March 1874.",
   "McKee, Kentucky. The bond for the marriage of Wm Lunsford and Susan Dickson, dated 7 March 1874."
  ],
  [
   "Big Creek, Clay County, Kentucky. Taylor, 17, a farmer, his wife Armilda, 24, and their son Loyd, 1. They had been married a year.",
   "Big Creek, Kentucky. Taylor, 17, a farmer, his wife Armilda, 24, and their son Loyd, 1. They had been married a year."
  ],
  [
   "Big Creek, Clay County, Kentucky. Armilda, 36, runs her own farm with her children Loyd, Tommy, Delia, Florence, Sherman and Stella.",
   "Big Creek, Kentucky. Armilda, 36, runs her own farm with her children Loyd, Tommy, Delia, Florence, Sherman and Stella."
  ]
 ],
 "georgeson-hiam": [
  [
   "1900 census, Crop Mine, Pennington County, South Dakota",
   "1900 census, Crop Mine, South Dakota"
  ],
  [
   "A \"John and Mary Young\" in Bergen Township, McLeod County, who may be the Jungs with their ages misrecorded.",
   "A \"John and Mary Young\" in Bergen Township, Minnesota, who may be the Jungs with their ages misrecorded."
  ],
  [
   "A close-up of the 1912 plat map: The 1912 plat names Julius Jung in section 35, Belle River Township.",
   "A close-up of the 1912 plat map: The 1912 plat names Julius Jung in section 35, Belle River Township, Minnesota."
  ],
  [
   "Addison and Eleuthera Dain in Centerville, Allegany County, New York, with their children, including five-year-old James, five years before the move to Wisconsin.",
   "Addison and Eleuthera Dain in Centerville, New York, with their children, including five-year-old James, five years before the move to Wisconsin."
  ],
  [
   "Birgit (Guttormsdatter) Lee, born in Hemsedal in 1821, died in Freeman Township.",
   "Birgit (Guttormsdatter) Lee, born in Hemsedal in 1821, died in Freeman Township, Wisconsin."
  ],
  [
   "Carl Justin and Anna Maria Berg's growing family in Bartlett Township, including five-year-old Elmo.",
   "Carl Justin and Anna Maria Berg's growing family in Bartlett Township, North Dakota, including five-year-old Elmo."
  ],
  [
   "Carpenter Isaac Hoisington, 24, his wife Margret, 21, born in Canada, and their little son James in Le Roy Township, Bremer County.",
   "Carpenter Isaac Hoisington, 24, his wife Margret, 21, born in Canada, and their little son James in Le Roy Township, Iowa."
  ],
  [
   "Christian and Elizabeth (Liv) Hiam and their children in Freeman Township, with her widowed mother, 'Amanda' Lee, two doors away.",
   "Christian and Elizabeth (Liv) Hiam and their children in Freeman Township, Wisconsin, with her widowed mother, 'Amanda' Lee, two doors away."
  ],
  [
   "Christian's brother Erick also emigrated; he died in the Town of Sterling, Vernon County.",
   "Christian's brother Erick also emigrated; he died in the Town of Sterling, Wisconsin."
  ],
  [
   "Crop Mine, Pennington County, South Dakota",
   "Crop Mine, South Dakota"
  ],
  [
   "Frank's brother Emil registered for the World War I draft in Pine County. His card shows he was born in Waconia in 1897, so John and Mary lived near Antonia that year.",
   "Frank's brother Emil registered for the World War I draft in Pine County, Minnesota. His card shows he was born in Waconia in 1897, so John and Mary lived near Antonia that year."
  ],
  [
   "George Hiam appears in Ransom County, a Wisconsin-born bachelor who had come west to the Dakota prairie.",
   "George Hiam appears in Ransom County, North Dakota, a Wisconsin-born bachelor who had come west to the Dakota prairie."
  ],
  [
   "Henry and Marie Wunder still farming in Tuller Township, now with their American-born children.",
   "Henry and Marie Wunder still farming in Tuller Township, North Dakota, now with their American-born children."
  ],
  [
   "Issued in 1916 by the Ransom County court in Lisbon, listing his wife Marie and their children. Seven years after landing at Quebec, he became an American citizen.",
   "Issued in 1916 by the Ransom County court in Lisbon, North Dakota, listing his wife Marie and their children. Seven years after landing at Quebec, he became an American citizen."
  ],
  [
   "James M. Hoisington, Margaret's eldest son, at Crop Mine, Pennington County, South Dakota: born 1854 in Wisconsin, father born Vermont, mother born Canada.",
   "James M. Hoisington, Margaret's eldest son, at Crop Mine, South Dakota: born 1854 in Wisconsin, father born Vermont, mother born Canada."
  ],
  [
   "Jenny was running a farm household in the Town of Buena Vista, Portage County. Her daughter Marian, 18, was doing farm work, 48 hours that week.",
   "Jenny was running a farm household in the Town of Buena Vista, Wisconsin. Her daughter Marian, 18, was doing farm work, 48 hours that week."
  ],
  [
   "Johann and Maria Jung lived in Helen Township, McLeod County, with a twelve-year-old granddaughter, Katy. Were they Julius's parents?",
   "Johann and Maria Jung lived in Helen Township, Minnesota, with a twelve-year-old granddaughter, Katy. Were they Julius's parents?"
  ],
  [
   "John and Mary Zbytovsky farmed in Mission Creek Township, Pine County, Minnesota, six years after the Great Hinckley Fire swept the area. Twelve-year-old Frank is listed among their children.",
   "John and Mary Zbytovsky farmed in Mission Creek Township, Minnesota, six years after the Great Hinckley Fire swept the area. Twelve-year-old Frank is listed among their children."
  ],
  [
   "Julius Jung, a German-born farmer, became a United States citizen in the Douglas County court.",
   "Julius Jung, a German-born farmer, became a United States citizen in the Douglas County court in Minnesota."
  ],
  [
   "Julius and Maria Jung farmed in Belle River Township, Douglas County, Minnesota, with a growing family that included their daughter Minnie.",
   "Julius and Maria Jung farmed in Belle River Township, Minnesota, with a growing family that included their daughter Minnie."
  ],
  [
   "Julius and Maria Jung still farming in Belle River Township, nearly forty years after Julius left Germany.",
   "Julius and Maria Jung still farming in Belle River Township, Minnesota, nearly forty years after Julius left Germany."
  ],
  [
   "Justin and Mary Berg were farming in Bartlett Township, Ramsey County, with their first children. Her brother Fred Aronson and Justin's brother John lived on neighbouring farms.",
   "Justin and Mary Berg were farming in Bartlett Township, North Dakota, with their first children. Her brother Fred Aronson and Justin's brother John lived on neighbouring farms."
  ],
  [
   "Taken a year after their wedding: George Hiam, 45, his young wife Thea and baby Clifford farming in Hanson Township, Ransom County.",
   "Taken a year after their wedding: George Hiam, 45, his young wife Thea and baby Clifford farming in Hanson Township, North Dakota."
  ],
  [
   "The 1912 plat map of Belle River Township, Douglas County, shows the farms of the Jungs and their neighbors.",
   "The 1912 plat map of Belle River Township, Minnesota, shows the farms of the Jungs and their neighbors."
  ],
  [
   "The 1912 plat names Julius Jung in section 35, Belle River Township.",
   "The 1912 plat names Julius Jung in section 35, Belle River Township, Minnesota."
  ],
  [
   "The Dailey households in the Town of St. Lawrence, a snapshot of the Irish family's first farming generation in Waupaca County.",
   "The Dailey households in the Town of St. Lawrence, a snapshot of the Irish family's first farming generation in Waupaca County, Wisconsin."
  ],
  [
   "The Fairview column of 15 March noted that George Hiam had bought a team of mules, a glimpse of homestead farming in Ransom County.",
   "The Fairview column of 15 March noted that George Hiam had bought a team of mules, a glimpse of homestead farming in Ransom County, North Dakota."
  ],
  [
   "The Lees had traded the city for a farm in Arendahl Township, Fillmore County, Minnesota, where they spent the rest of their lives.",
   "The Lees had traded the city for a farm in Arendahl Township, Minnesota, where they spent the rest of their lives."
  ],
  [
   "The United States granted Christian Hoium 40 acres in section 14 of Freeman Township, Crawford County, Wisconsin: the family's first American land.",
   "The United States granted Christian Hoium 40 acres in section 14 of Freeman Township, Wisconsin: the family's first American land."
  ],
  [
   "The United States granted Eleuthera Dain 80 acres of Waupaca County land in her own name, which was rare for a married woman.",
   "The United States granted Eleuthera Dain 80 acres of land in Waupaca County, Wisconsin, in her own name, which was rare for a married woman."
  ],
  [
   "The Wunder household on its farm in Tuller Township, north of Lisbon.",
   "The Wunder household on its farm in Tuller Township, North Dakota, north of Lisbon."
  ],
  [
   "The Wunders farming in Island Park Township near Lisbon. The census gives Henry's birthplace as Saratov province, and Marie's and her parents' as Samara province, across the Volga.",
   "The Wunders farming in Island Park Township, North Dakota, near Lisbon. The census gives Henry's birthplace as Saratov province, and Marie's and her parents' as Samara province, across the Volga."
  ]
 ],
 "mustermann-vandersample": [
  [
   "Otto and Clara's marriage licence, Comal County, June 1910.",
   "Otto and Clara's marriage licence, Comal County, Texas, June 1910."
  ]
 ]
}
SKIP_DIRS = {'.git', 'tools', 'node_modules', 'vendor', 'images', 'fonts'}
def main():
    ed = EDITS.get(ARCH, []); changed = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not f.endswith(('.html', '.js', '.json')): continue
            p = pathlib.Path(dp) / f; s = p.read_text(encoding='utf-8', errors='strict'); o = s
            for a, b in ed:   # whole captions only, so a place's own name elsewhere (maps, calendar, place lists) never changes
                s = s.replace(a, b)
                ja, jb = json.dumps(a, ensure_ascii=False)[1:-1], json.dumps(b, ensure_ascii=False)[1:-1]
                if ja != a: s = s.replace(ja, jb)
            if s != o: changed.append(str(p.relative_to(ROOT)));  None if '--check' in sys.argv else p.write_text(s, encoding='utf-8')
    if '--check' in sys.argv and changed: print('would change', ', '.join(changed)); sys.exit(1)
    print(('changed: ' + ', '.join(changed)) if changed else 'up to date')
if __name__ == '__main__': main()
