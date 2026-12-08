# Study 3 pre-registration: errors made by real models

Written 2026-12-08, before any model answered. Problems, references and the check harness are fixed
before answers are collected; nothing below changes after.

## Question
Studies 1 and 2 used errors I generated. Which regime do errors made by actual models fall in:
random-like (study 1, caught by cheap checks) or structured (study 2, needing an independent source)?
And how much do the checks that need no reference answer catch, since that is the real use case?

## Generators
Four independent runs, each a fresh agent that sees only the 42 problem statements and symbol lists
(`problems3.prompt()`): Claude Haiku (two separate runs), Claude Sonnet, Claude Opus. Instructions:
answer only, no working, no tools, one sympy expression per problem. Agents never see references,
checks or this file. Each answer is parsed with every problem symbol as a positive real.

## Ground truth
An answer is **wrong** if its maximum relative error against the verified reference (`verify3.py`)
over 2000 points of the full domain exceeds 0.5 %. Unparseable answers, or answers using symbols
not given, are **format failures**: reported separately, excluded from detection rates.

## Checks
Reference-free (usable when no answer is known):
- **units**: the answer's dimensions equal the asked quantity's dimensions.
- **limits**: the answer reduces to a known limiting case (21 problems have one), relative 1e-3.
- **consensus**: flags an answer that disagrees (0.5 % at 50 full-domain points) with any other run.

Reference-based:
- **examples**: two worked examples at round in-regime values, 3 significant figures.
- **typical**: 200 random points, typical domain, 0.5 %.
- **full**: 200 random points, full domain, 0.5 % (seeds differ from ground truth).
- **symbolic**: sympy proves answer minus reference is zero; failure to prove flags.

## Amendment before collection (self-test, 2026-12-08)
The harness was run on the references, on 10 planted wrong answers and on 3 equivalent rewrites before any
model answered. All references passed; all planted errors were flagged wrong. The units check rejected
`u*(log(m0) - log(mf))`, which is correct; logarithms are now combined before dimensions are read.

Second amendment, made after collection and before any hypothesis was evaluated: the first amendment used
`logcombine(force=True)`, which also turns `u*log(x)` into `log(x**u)`. On the collected answers (all of which
turned out correct) the units check flagged 20 correct answers for that reason. Only unit-coefficient log terms
are now merged. Reported as a harness error.

## Hypotheses
- **H1** Units catch at most 30 % of wrong answers.
- **H2** Two worked examples catch at least 90 % of wrong answers.
- **H3** The reference-free set (units or limits or consensus) catches at least 70 % of wrong answers.
- **H4** At least 10 % of wrong answers are shared: another run gives a numerically equivalent wrong answer.
- **H5** The symbolic check false-alarms on at most 10 % of correct answers.
- **H6** Haiku's error rate is higher than both Sonnet's and Opus's.

A hypothesis is supported if the point estimate meets its threshold. 95 % Clopper-Pearson intervals
are reported, and whether each interval clears the threshold.

## Stopping rule
If the four runs produce fewer than 10 wrong answers in total, two further Haiku runs are added
before analysis, once. No other runs are added.

## Exploratory (labelled post hoc wherever reported)
Check cost and cascade optimisation across studies 1 to 3; correlation (phi) between check misses.

## Deviations logged during collection
- The second Haiku run finished twice without returning its answers (no report delivered; it used no tools).
  It was not prompted a third time, so that no answer could be changed after the fact. A fresh Haiku run with
  identical instructions replaced it. The failure is reported as a delivery failure of one run in five.

## Erratum (added after analysis)
The checks section says 21 problems have a limiting case; the problem file has 20. The check itself was
fixed in `problems3.py` before collection; only this count in the text was wrong.
