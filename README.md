# The Quiet Toll: Doomscrolling and the Narrowing of Everyday Emotion

A research synthesis, a testable model, and open tools for measuring how compulsive negative scrolling affects daily life and emotion.

Author: Humaid Bin Abed Alaryani, Zayed University, Abu Dhabi
Status: preprint v0.2, not peer reviewed. **No data has been collected. This repo contains no empirical results.**

## What's here

```
doomscrolling-affect-study/
├── README.md                  you are here
├── SOURCES_AUDIT.md           every reference and claim, and how each was verified
├── PUBLISHING_STANDARDS.md    how the work lines up with APA 7 and preprint norms
├── PUBLISHING_CHECKLIST.md    steps to verify, build and publish
├── index.html                 project webpage (GitHub Pages)
├── paper/
│   ├── paper.md               the whitepaper
│   ├── paper.tex              LaTeX version
│   ├── build_pdf.sh           rebuilds paper.tex and paper.pdf from paper.md
│   └── paper.pdf              compiled draft
├── analysis/
│   ├── analysis_template.py   scoring, reliability and correlation pipeline
│   └── config_example.json    maps your CSV columns to scales
├── data/
│   ├── README.md
│   ├── codebook.csv           every expected column, with draft item text
│   └── survey_template_EMPTY.csv
├── hf/
│   └── README.md              Hugging Face dataset/protocol card
├── requirements.txt
├── CITATION.cff
└── LICENSE                    MIT (code); paper text is CC BY 4.0
```

## The idea in one paragraph

Research on doomscrolling mostly measures anxiety and distress. People also describe quieter changes: feeling numb to bad news, a constant low-level alertness, a sense that nothing they do matters, less room for awe, attention stuck on the last headline, and being only half-present with the people around them. The paper pulls together the peer-reviewed evidence for each of these, rates how strong it is, and proposes a five-stage model (the Doomscrolling Affective Loop) with five predictions anyone can test.

## Run the analysis

Python 3.10 or newer.

```bash
pip install -r requirements.txt

# 1. Check the pipeline works. This uses random numbers and every output is stamped SIMULATED.
python analysis/analysis_template.py --selftest --config analysis/config_example.json --out selftest_output/

# 2. Run on your own collected data.
python analysis/analysis_template.py --data data/your_survey.csv --config analysis/config_example.json --out results/
```

The script:

- checks every answer is inside its allowed range and sets bad values to missing (and tells you)
- reverse-scores the items you list
- scores each scale as an item mean, only when at least 80% of its items are answered
- reports Cronbach's alpha and corrected item-total correlations
- runs Pearson and Spearman correlations with bootstrap 95% CIs, plus Holm and Benjamini-Hochberg corrections
- runs partial correlations controlling for the covariates in the config (age and daily social media hours by default)
- writes a `report.md` with the input file's SHA-256 hash so anyone can confirm which data produced which numbers

It refuses to run `--data` on a file produced by `--selftest`, so simulated numbers can't sneak into a real analysis.

A known-answer check was run during development: on generated data with a built-in correlation of 0.5 (attenuated by measurement noise), the pipeline recovered r = 0.45 with alpha above 0.90 for both scales, and the Holm and BH corrections matched hand calculation.

## Instruments

| Scale | Status | Notes |
|---|---|---|
| Doomscrolling Scale (Sharma, Lee & Johnson, 2022) | Validated | Items not reproduced. Get them from the open-access article. Confirm item count and response range. |
| Positive and negative affect | Your choice | Use a validated measure you have permission to use. |
| Feed Affect Spectrum Inventory (FASI), 5 subscales, 15 items | **Draft, not validated** | Written for this project: blunting, hypervigilance, helplessness, awe and curiosity, presence. Needs cognitive interviews and factor analysis before anyone treats it as a measure. |

## How to cite

See `CITATION.cff`. If you use the FASI draft items, please say they are unvalidated.

## Ethics

Collecting survey data from people needs approval from your institution's research ethics committee and informed consent. Don't upload identifiable data to GitHub or Hugging Face. The `.gitignore` blocks most CSV files in `data/` for this reason.

## License

Code: MIT (see `LICENSE`). Paper text and the codebook: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party questionnaires keep their own terms.
