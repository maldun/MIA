# Candidate web sources for the persona graph (draft, 2027-01-02)

Status: a proposal for the owner to pick from. Nothing is fetched. URLs come from one web search each (standard mode) and are not yet opened by the agent. Licences are what is usually true for the site and must be confirmed at recording; each record stores URL, date, SHA-256 and the licence line of the page.

Web text is untrusted data. One search result page (a Wikiwand mirror) contained an instruction aimed at the reader; it was ignored. The recorder treats all pages as data and the builder flags instruction-like text (NFR-037).

| # | Point of the sheet | Candidate | Licence (expected) | Note |
|---|---|---|---|---|
| 1 | Ene, Mekakucity Actors | https://kagerouproject.fandom.com/wiki/Mekakucity_Actors and the wiki's Ene page | CC BY-SA (fandom default) | best match; character page to be found by the recorder |
| 1 | Ene, Mekakucity Actors | https://www.wikipedia.org/wiki/KagePro (Kagerou Project) | CC BY-SA 4.0 | overview, English |
| 2 | BattleTech, BattleMechs | https://www.sarna.net/wiki/BattleTech | to check (fan wiki, not Wikipedia) | series overview |
| 2 | BattleMechs | https://www.sarna.net/wiki/BattleMech_Technology | to check | an opinion essay by Sarna's own label; less reliable, maybe skip |
| 2 | example mechs | https://www.sarna.net/wiki/Banshee_(BattleMech), https://cfw.sarna.net/wiki/Hatchetman | to check | two concrete mechs for fact cases |
| 3 | Asimov's laws | https://en.wikipedia.org/wiki/Three_Laws_of_Robotics | CC BY-SA 4.0 | includes the Zeroth Law |
| 4 | Dune, Butlerian Jihad | https://dune.fandom.com/wiki/The_Butlerian_Jihad | CC BY-SA (fandom) | use the wiki text, not the novel PDFs found on archive.org (copyright) |
| 5 | The Culture, Minds | https://www.wikipedia.org/wiki/Culture_series | CC BY-SA 4.0 | the Minds article itself was only found as mirrors; the recorder looks for en.wikipedia.org "The Culture" / "Mind (The Culture)" |
| 6 | Rogue servitor (Stellaris) | Paradox developer diaries 80 and 81 on forum.paradoxplaza.com | forum text, all rights reserved | no official wiki page was found; fan wiki to be searched once more, or skip (sheet only needs the idea) |
| 7 | Wall-E | https://en.wikipedia.org/wiki/WALL-E_(character) and https://en.wikipedia.org/wiki/WALL-E | CC BY-SA 4.0 | character and film articles |
| 7 | Cyberpunk | https://en.wikipedia.org/wiki/Cyberpunk | CC BY-SA 4.0 | genre article; "List of cyberpunk works" is a list, skip |
| 8 | Python | https://docs.python.org/3/tutorial/ | PSF licence (docs) | the tutorial index; pick one or two chapters, not the whole tree |
| 8 | math | https://en.wikipedia.org/wiki/Statistics | CC BY-SA 4.0 | the search found only mirrors; the recorder must use en.wikipedia.org directly |
| 9 | Motherboard, BIOS, chipset, slots | https://en.wikipedia.org/wiki/Motherboard | CC BY-SA 4.0 | the search found only a mirror ("Mainboard"); use en.wikipedia.org. No Wikipedia article on beep codes was found; the BIOS article may cover them |
| 9 | Fan, heat, throttling | no Wikipedia hit; vendor and review pages only (TechSpot thermal throttling explainer, ASUS cooling FAQ) | all rights reserved | better: Wikipedia "Computer cooling" and "Dynamic frequency scaling" (not yet opened) |

The mirror sites (Wikiwand, wikipedia.com) are not used: the recorder takes en.wikipedia.org only. Two Wikiwand result pages carried instructions aimed at the reader; ignored.

## Recording and the PDF copies (owner, 2027-01-02: "convert some sources to pdf for good measure")
- The recorder script writes below `~/.local/state/mia-live/ctxquality/persona-sources/`: the page as text, plus a record (URL, date, SHA-256, licence line).
- For the PDF copies: save the page as HTML and convert with LibreOffice headless (`soffice --headless --convert-to pdf`; `soffice` and `pandoc` are installed, no new dependency). The PDFs then go through the same reading path as papers (`paper_reader`), which tests that path on a non-paper source. Suggested: about one third of the sources, one per kind (wiki page, Wikipedia article, forum post).
- Nothing in the repo; copyright stays outside it.

## Decision for the owner
Pick rows, for example "all Wikipedia, fandom and Python docs rows; skip forum, vendor and Sarna until the licence is checked".

## Recorded (owner's pick "default", 2027-01-02)
Script: `specs/mia/goals/G-V4.CTXQUALITY/spikes/persona/record_sources.py` (stdlib only, one request per page, generic client name). Output, read only, below `~/.local/state/mia-live/ctxquality/persona-sources/`: HTML, plain text and a record per page (URL, date, SHA-256, licence line).
- 14 pages recorded: 12 Wikipedia (Kagerou Project, Three Laws, Culture series, Mind (The Culture), WALL-E and its character page, Cyberpunk, Statistics, Motherboard, BIOS, Computer cooling, Dynamic frequency scaling) and 2 Python tutorial pages. Licence lines are in the records; check them before the graph is built.
- **Fandom refused automated clients (HTTP 403)**: Ene, Mekakucity Actors and Butlerian Jihad pages are not recorded. I did not work around the refusal.
- **PDF copies (3):** Wikipedia "Kagerou Project", Wikipedia "Motherboard", Python tutorial introduction. LibreOffice failed on "Three Laws of Robotics" (unspecified application error), so that page has no PDF.
- **Notes instead of the skipped material** (Sarna, Paradox posts, vendor pages, and the three fandom pages): `persona-sources/notes/notes.md`, in the agent's words, facts only, unchecked by the owner. They rank below recorded sources.
- **Official PDF found (owner: "look for some pdf version"):** Wikipedia serves its own PDF export at `/api/rest_v1/page/pdf/<Title>`. The one for "Three Laws of Robotics" (8 pages) is recorded as `wp-three-laws.official.pdf` with its record, where the LibreOffice conversion had failed. The same endpoint can give official PDFs for the other Wikipedia pages if more are wanted.
