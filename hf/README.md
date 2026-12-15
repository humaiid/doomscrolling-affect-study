---
license: cc-by-4.0
language:
  - en
pretty_name: "Doomscrolling and Everyday Emotion: Survey Protocol and Coding Schema"
tags:
  - psychology
  - digital-wellbeing
  - doomscrolling
  - survey
  - codebook
  - social-media
  - protocol
size_categories:
  - n<1K
configs:
  - config_name: codebook
    data_files:
      - split: train
        path: codebook.csv
  - config_name: survey_template
    data_files:
      - split: train
        path: survey_template_EMPTY.csv
---

# Doomscrolling and Everyday Emotion: Survey Protocol and Coding Schema

**This repository holds a measurement protocol, not a dataset of responses.** There are no participant records here. The `survey_template` file has column headers and no rows.

- Paper and code: [GitHub repo](https://github.com/humaiid/doomscrolling-affect-study)
- Project page: [https://humaiid.github.io/doomscrolling-affect-study/](https://humaiid.github.io/doomscrolling-affect-study/)
- Author: Humaid Bin Abed Alaryani, Zayed University
- Version: 0.2 (December 2026)

## What it's for

Researchers who want to test whether doomscrolling relates to more than anxiety: emotional blunting, hypervigilance, helplessness, lost awe and curiosity, and reduced presence with other people. The schema lines up with the analysis script in the GitHub repo, so data collected with it can be scored and analyzed with one command.

## Files

| File | What it is |
|---|---|
| `codebook.csv` | One row per survey column: scale, item text (for draft items only), scoring direction, response scale, timeframe, status |
| `survey_template_EMPTY.csv` | Header row only, in the column order the analysis script expects |

## Schema

| Block | Columns | Status |
|---|---|---|
| ID and covariates | `participant_id`, `age`, `social_media_hours_daily` | Required |
| Doomscrolling Scale | `ds_01` to `ds_15` | Validated instrument (Sharma, Lee & Johnson, 2022, https://doi.org/10.1037/tmb0000059). Item wording is not included here. Check item count and response range against the original. |
| Affect | `na_01` to `na_10`, `pa_01` to `pa_10` | Use a validated affect measure you are licensed to use |
| Feed Affect Spectrum Inventory (FASI) | `eb_1-3`, `hv_1-3`, `hl_1-3`, `ac_1-3`, `pr_1-3` | **Draft. Not validated.** 1 = strongly disagree to 5 = strongly agree, past two weeks. Reverse-keyed: `ac_3`, `pr_2`, `pr_3` |

FASI subscales: `eb` emotional blunting, `hv` hypervigilance, `hl` helplessness, `ac` awe and curiosity, `pr` presence with others.

## Known limitations

- The FASI items are a first draft. They have had no cognitive interviewing, no factor analysis and no reliability testing on real people. Results from them are exploratory.
- The schema is cross-sectional. It can show association, not cause.
- It's in English only. An Arabic version would need forward and back translation.

## Ethics and personal data

If you collect data with this schema, get ethics approval and informed consent first. Do not upload responses that could identify anyone. Before sharing any dataset built from it, remove free text, exact dates and any rare combinations of demographics.

## Citation

```bibtex
@misc{alaryani2026quiettoll,
  author = {Alaryani, Humaid Bin Abed},
  title  = {The Quiet Toll: Doomscrolling and the Narrowing of Everyday Emotion},
  year   = {2026},
  note   = {Preprint v0.2. Protocol and code: https://github.com/humaiid/doomscrolling-affect-study}
}
```
