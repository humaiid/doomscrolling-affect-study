# Publishing standards check

How this project lines up with the conventions psychology publishers, preprint servers and open-science platforms use. Checked 15 December 2026.

## Paper

| Standard | Where it comes from | Status in this paper |
|---|---|---|
| Author-date citations; "et al." for 3+ authors from the first citation; "and" in narrative, "&" in parentheses | APA Publication Manual, 7th ed., sections 8.10-8.36 | Done. Every citation links to its reference. |
| One alphabetical reference list, sentence-case titles, italic journal and volume, DOI as https URL, hanging indent | APA 7, chapter 9 | Done |
| Print year for articles that appeared online first (e.g. McLaughlin et al., 2023, 2025) | APA 7 | Done |
| Abstract of 250 words or fewer, with keywords | APA 7, section 2.9 | Done (214 words) |
| A Method section saying how sources were found and checked, and that the review is narrative, not systematic | Standard reviewer expectation for literature reviews | Done (Section 2) |
| Disclosure of generative AI use | APA Journals policy on generative AI | Not in the paper, at the author's choice. APA journals and many universities require it, so check the AI policy of anywhere you submit this. |
| Data and code availability statement | APA Journals and TOP guidelines | Done (Declarations) |
| Funding, competing interests, CRediT contributions, ethics statement | Common journal requirement | Done |
| Preprint shows version, date and "not peer reviewed" on the first page | "A Guide to Posting and Managing Preprints", *Advances in Methods and Practices in Psychological Science* (2021) | Done |
| Preprint text under an open license, usually CC BY 4.0 | OSF/PsyArXiv guidance | Done: text CC BY 4.0, code MIT |
| No unresolved notes in the published version | Every publisher | Done. No notes or brackets remain. |

## Repository and data card

| Standard | Status |
|---|---|
| README with purpose, structure, how to run, license, citation | Done |
| `LICENSE` file (MIT for code) plus a stated text license | Done |
| `CITATION.cff` so GitHub shows a "Cite this repository" button | Done |
| No participant data in the repository; `.gitignore` blocks stray CSV files | Done |
| Hugging Face dataset card with YAML metadata (license, language, tags, size, configs) | Done. License set to CC BY 4.0 because the card holds text, not code. |
| Clear statement that the card is a protocol with no participant data | Done |

## What this project is not

- It is not peer reviewed. Call it a preprint or working paper.
- It is not a systematic review. Don't describe it with PRISMA language.
- It reports no results. The FASI items are drafts, not a validated scale.

## Optional, if you want a DOI

- **PsyArXiv** (via OSF): free; moderators check scope and completeness before posting, usually within 24 to 72 hours. Gives the preprint a DOI.
- **Zenodo + GitHub release**: archives a snapshot of the repository and gives the code its own DOI.
