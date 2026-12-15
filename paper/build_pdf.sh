#!/usr/bin/env bash
# Rebuild paper.tex and paper.pdf from paper.md.
# Needs: pandoc, and a LaTeX install with pdflatex (or upload paper.tex to Overleaf instead).
set -euo pipefail
cd "$(dirname "$0")"

pandoc paper.md -s -o paper.tex --columns=60 \
  -V geometry:margin=1in -V fontsize=11pt -V documentclass=article \
  -V colorlinks=true -V linkcolor=blue -V urlcolor=blue

python3 - <<'EOF'
# Smaller font for the wide table, and APA-style hanging indent for the reference list.
p = "paper.tex"
s = open(p, encoding="utf-8").read()
s = s.replace("\\begin{longtable}", "\\footnotesize\\begin{longtable}")
s = s.replace("\\end{longtable}", "\\end{longtable}\\normalsize")
marker = "{References}\\label{references}}"
if marker in s and "\\setlength{\\leftskip}{0.5in}" not in s:
    head, tail = s.split(marker, 1)
    tail = tail.replace("\\end{document}", "\\par\\endgroup\n\\end{document}")
    s = head + marker + "\n\\begingroup\\setlength{\\parindent}{-0.5in}\\setlength{\\leftskip}{0.5in}\n" + tail
open(p, "w", encoding="utf-8").write(s)
EOF

pdflatex -interaction=nonstopmode paper.tex >/dev/null
pdflatex -interaction=nonstopmode paper.tex >/dev/null
echo "Built paper.pdf"
