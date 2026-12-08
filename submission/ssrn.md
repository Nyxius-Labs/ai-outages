# SSRN submission

**Title:** When the Model Goes Down: AI Outages and Developer Activity on GitHub

**Abstract:** in `ssrn_abstract.txt` (186 words, 1064 characters; rewritten 2026-12-07 after the rigor audit). SSRN's form takes plain text. It is shorter than the arXiv abstract because SSRN shows the abstract on the landing page above the download button, and economists skim it there.

**Keywords** (SSRN asks for a comma-separated list):

```
generative AI, coding agents, service outages, software development, GitHub, productivity, technology dependence, pre-registration
```

**JEL codes:** O33, J24, L86, D24

| Code | Name | Why it fits |
|---|---|---|
| O33 | Technological Change: Choices and Consequences; Diffusion Processes | The paper is about what happens once a new technology has been adopted and built into work, which is the consequence side of adoption. |
| J24 | Human Capital; Skills; Occupational Choice; Labor Productivity | The outcome is the output of individual developers per hour, a labour-productivity measure, and the main result is about how workers respond when a tool they rely on is missing. |
| L86 | Information and Internet Services; Computer Software | The setting is software production, and the input that fails is an online AI service. |
| D24 | Production; Cost; Capital; Total Factor Productivity; Capacity | The design measures how much output depends on one input, in the tradition of the electricity-shortage studies the paper cites. |

Codes considered and left out:
- **O31** (innovation and invention): the paper measures output, not innovation.
- **L15** (information and product quality) or **L14** (supplier relationships): the reliability of providers is discussed in the conclusion but not measured.
- **C93** (field experiments): there is no experiment; the design is a natural experiment with permutation inference, which JEL does not code separately.

If SSRN allows only three codes for a given network, keep O33, J24, L86.

**Networks to choose on SSRN:** Economics Research Network (ERN), sub-network on "Innovation" and on "Labor: Productivity"; Information Systems & eBusiness Network (ISN). Information Systems & eBusiness reaches the IS-economics readers who attend WISE and ICIS.

**Paper text:** the JEL codes and keywords are not in `main.tex` yet. If you want them on the title page, add after the abstract:

```latex
\medskip\noindent\textbf{JEL codes:} O33, J24, L86, D24.\quad \textbf{Keywords:} generative AI, coding agents, service outages, software development, GitHub.
```

**PDF to upload:** the PDF that `arxiv/make_arxiv.py` writes to `arxiv/ms_tectonic.pdf` (same source as the arXiv upload), or the Overleaf PDF once the author line and date line are fixed. SSRN shows the PDF as-is, so the "Preliminary; do not cite" date line should go first.
