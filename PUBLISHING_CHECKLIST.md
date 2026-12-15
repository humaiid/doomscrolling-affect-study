# 15-minute publishing checklist

Honest timing: the publishing steps take about 15 minutes. Clearing every flag in step 1 can take longer if a library record is slow to find. Don't skip step 1 to hit the clock.

## 1. Final read (5 min)

All references are checked and every note has been cleared. Read the PDF once, out loud if you can, and change anything you wouldn't say yourself. Confirm the Funding and Competing interests lines in Declarations are true.

## 2. Rebuild the PDF (1 min)

Your usernames (humaiid on GitHub and Hugging Face) are already in every link. After editing `paper/paper.md`, rebuild:

```bash
bash paper/build_pdf.sh
```

It needs `pandoc` and LaTeX. No LaTeX on your laptop? Upload `paper/paper.tex` to Overleaf (New Project, Upload Project) and click Recompile. If you edit `paper.md` there instead, ask me to rebuild it.

Check the self-test still runs:

```bash
pip install -r requirements.txt
python analysis/analysis_template.py --selftest --config analysis/config_example.json --out selftest_output/
```

## 3. Push to GitHub and turn on Pages (4 min)

```bash
git init
git add .
git commit -m "Preprint v0.2: paper, sources audit, protocol, analysis code"
git branch -M main
git remote add origin https://github.com/humaiid/doomscrolling-affect-study.git
git push -u origin main
```

(Create the empty public repo on github.com first, with no README, so the push doesn't conflict.)

Then on GitHub: **Settings > Pages > Source: Deploy from a branch > Branch: main, folder: / (root) > Save.** The site appears at `https://humaiid.github.io/doomscrolling-affect-study/` in a minute or two.

- [ ] Open the live page. Click every button. The PDF should open; the audit and GitHub links should resolve.

## 4. Publish the protocol on Hugging Face (2 min)

```bash
pip install -U huggingface_hub
huggingface-cli login            # paste a write token from huggingface.co/settings/tokens
huggingface-cli repo create doomscrolling-affect-protocol --type dataset
huggingface-cli upload humaiid/doomscrolling-affect-protocol hf/ . --repo-type dataset
```

On newer versions of `huggingface_hub` the command is `hf` instead of `huggingface-cli` (`hf auth login`, `hf repo create ... --repo-type dataset`, `hf upload ...`). The old name still works with a warning.

The `hf/` folder already holds the card (`README.md`, same as `hf_README.md` at the root), `codebook.csv` and the empty template.

- [ ] Open the dataset page. The card should render with no YAML error banner, and the viewer should show the codebook.

## 5. Put it on your application form honestly (2 min)

Describe it as what it is. Suggested wording:

> **The Quiet Toll: Doomscrolling and the Narrowing of Everyday Emotion** (2026). Self-directed preprint and open research protocol: literature synthesis, testable model, survey schema and analysis code. Not peer reviewed; no data collected yet.
> Paper and code: https://github.com/humaiid/doomscrolling-affect-study
> Project page: https://humaiid.github.io/doomscrolling-affect-study/
> Protocol: https://huggingface.co/datasets/humaiid/doomscrolling-affect-protocol

Do:
- [ ] Say "preprint" or "working paper", never "published paper" or "journal article".
- [ ] Say "no data collected yet" if the form asks about results or methods.
- [ ] If the form asks whether you used AI tools, answer honestly.
- [ ] Be ready to explain any section in your own words in an interview. Read the paper out loud once and change anything you wouldn't say.

Don't:
- List the self-test numbers as findings. They're random.
- Call the FASI items a validated scale.

## Optional next steps

- Post the PDF to PsyArXiv (via osf.io) for a DOI. It's free. Moderators check every submission before it goes public, usually within 24 to 72 hours.
- Connect the GitHub repo to Zenodo and make a release to give the code its own DOI.
- Ask a faculty member at Zayed University to read it, and ask the research ethics office what approval you'd need to collect real survey data.
