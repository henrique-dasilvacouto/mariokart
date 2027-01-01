#!/bin/sh
set -eu
cd "$(dirname "$0")"
sed -e "s/{{BUILD_DATE}}/$(date +%Y-%m-%d)/g" \
    -e 's/^<!-- pagebreak -->$/\\newpage/' REPORT.md |
  pandoc --from=markdown+hard_line_breaks --pdf-engine=xelatex \
  -V papersize=a4 \
  -V geometry:margin=23mm \
  -V fontsize=12pt \
  -V linestretch=1.07 \
  -V colorlinks=true \
  -V 'header-includes=
\usepackage{fancyhdr,xcolor}\definecolor{ink}{HTML}{105A67}\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\color{ink}TU/e  ·  4SC000}
\fancyhead[R]{\small Optimal Control and Reinforcement Learning}
\fancyfoot[R]{\small Mario Kart challenge  /  \thepage}\setlength{\headheight}{15pt}
\usepackage{titlesec}
\titleformat*{\section}{\normalfont\Large\bfseries\color{ink}}
\titleformat*{\subsection}{\normalfont\large\bfseries\color{ink}}
\let\oldsection\section\renewcommand{\section}{\clearpage\oldsection}' -o mariokart-henrique/REPORT.pdf
