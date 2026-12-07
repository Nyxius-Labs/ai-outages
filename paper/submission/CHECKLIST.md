# Before submitting: tasks for you

Checked 3 December 2026. Items 1-5 block any public posting. Items 6-9 are the posting itself. Items 10-12 can wait until after posting.

## Blocking

### 1. Fill in the author line
`main.tex` line 13 still reads `\author{\todo{Authors} \\ Nyx(ius) Labs}`, which prints a red "[TODO: Authors]".
- Decide the author names, order, affiliation text (is it "Nyx(ius) Labs", "Nyxius Labs" or "Nyx Labs"? the parenthesis looks like a placeholder), and a contact email.
- Edit on the `paper-draft` branch (or in Overleaf), for example:
  ```latex
  \author{First Author\thanks{Nyxius Labs. Email: name@example.org. We thank ...}}
  ```
- arXiv and SSRN both ask for the same author list and order in their forms; keep them identical to the PDF.

### 2. Remove "Preliminary; do not cite" from the date line
`main.tex` line 14: `\date{Draft, \today. Preliminary; do not cite.}`. A posted paper should be citable. Replace with `\date{This version: \today}` or a fixed date. (`submission/arxiv/make_arxiv.py` already does this in the arXiv copy, but the Overleaf/SSRN PDF needs it in `main.tex`.)

### 3. Repository: it is already public; confirm that is what you want
The caller's note said the repository is private. It is not: `gh api repos/Nyxius-Labs/ai-outages` reports `"visibility": "public"`, and the repository's event feed shows it was created public at 22:08 UTC on 2 December 2026.
- If public is intended, nothing to do. Check once that nothing private is in the history: `git log --all --stat | less` on `main`; the committed data are group-by-hour counts and status-page JSON (no account names or IDs).
- If it should be private until submission, make it private now (`gh repo edit Nyxius-Labs/ai-outages --visibility private --accept-visibility-change-consequences`), but then item 4 fails and the paper's pre-registration claim needs another public record.

### 4. Pre-registration plan: public, and make the timestamp independent of git
The paper says the plan was committed before any outcome data were analysed (`docs/confirmation_plan.md`, commit 17e3ff7). Status:
- The commit was pushed to the public repository at **02:41:44 UTC on 3 December 2026** (repository events feed: `gh api repos/Nyxius-Labs/ai-outages/events`). The first results commit (a0a411b) was pushed at 04:06 UTC. So the plan is public and was public before the results, which is what the paper claims.
- A git commit date can be set by hand, so readers will trust the push record more. GitHub's own event record shows the push, but that feed expires after 90 days. GH Archive, which would be an independent copy, did not capture it: its hour file `2026-12-03-2.json.gz` is 4 MB instead of the usual ~100 MB and has no event for this repository (checked 3 December 2026). So make a lasting, independent timestamp now:
  - Save the event record: `gh api repos/Nyxius-Labs/ai-outages/events > docs/push_events_2026-12-03.json` and commit it (it proves nothing alone, but documents what GitHub showed).
  - Archive the plan's public URL on the Wayback Machine: open https://web.archive.org/save and paste `https://github.com/Nyxius-Labs/ai-outages/blob/17e3ff7dc1740ce071af2106d6254687965045d3/docs/confirmation_plan.md`. This dates the copy today, not at 02:41 UTC, so it shows the plan is unchanged, not when it was written.
  - The Zenodo release in item 5 gives a DOI-backed copy.
  - In the paper, describe the timing as it is: plan committed and pushed about 85 minutes before the first results commit, on the same day. Do not claim more than the record shows.
- Do not rewrite or force-push `main`; that would make the commit hash in the paper harder to verify.
- Suggested wording for the paper (for the text editor, not changed here): "committed and pushed to the public replication repository at 02:41 UTC on 3 December 2026 (commit 17e3ff7), before the confirmation outcomes were computed".

### 5. Add a licence and archive a release
- No `LICENSE` file exists, so nobody may legally reuse the code. On `main`: add `LICENSE` (MIT) and `data/LICENSE.md` with the text suggested in `submission/replication_statement.md` (derived data CC BY 4.0; status-page copies owned by Anthropic and GitHub; GitHub terms apply to GH Archive-derived data).
  ```bash
  gh repo edit Nyxius-Labs/ai-outages --description "Replication files: When the Model Goes Down (AI outages and software output)"
  ```
- Archive a release on Zenodo so the paper can cite a DOI: log in at https://zenodo.org with GitHub, go to https://zenodo.org/account/settings/github/, switch on `Nyxius-Labs/ai-outages`, then create a GitHub release (`gh release create v1.0 --target main --title "Working paper v1" --notes "Replication files for the first posted version"`). Zenodo mints the DOI within minutes. Free.
- Put the DOI into the data availability statement (`submission/replication_statement.md`) and the arXiv comments line.

## Posting

### 6. Use the checked bibliography
Copy `submission/refs_checked.bib` over `refs.bib` on `paper-draft` (keys unchanged), or change `\bibliography{refs}` to `\bibliography{refs_checked}`. Changes and sources: `submission/refs_changes.md`. Also ask the text editor to fix the 7 versus 8 October 2025 inconsistency noted there.

### 7. arXiv
1. Account: register at https://arxiv.org/user/register (free) with an institutional or project email.
2. Endorsement: first-time submitters to **econ.GN** need an endorsement from someone who has posted in econ. Start the submission; arXiv shows an endorsement code. Send it to a co-author or colleague with econ arXiv papers (they endorse at https://arxiv.org/auth/endorse). This can take days, so start now if you want to post before the 9 January deadline.
3. Rebuild the package after items 1, 2 and 6 and the parallel text edits:
   ```bash
   python3 submission/arxiv/make_arxiv.py      # writes submission/arxiv/arxiv_upload.tar.gz
   ```
4. Upload `arxiv_upload.tar.gz`. Primary econ.GN; cross-list cs.SE and cs.CY. Title, abstract (`submission/arxiv/abstract.txt`), comments line and licence (CC BY 4.0) are in `submission/arxiv/ARXIV.md`. Check arXiv's generated PDF before you confirm.
5. arXiv announces at 20:00 US Eastern on weekdays; submissions before 14:00 ET appear the same evening.

### 8. SSRN
1. Account at https://www.ssrn.com (free).
2. Submit the PDF with the abstract in `submission/ssrn_abstract.txt`, keywords and JEL codes from `submission/ssrn.md`. Choose the networks listed there.
3. SSRN takes a few days to approve. Post on arXiv first or the same day, so both versions say the same thing.

### 9. First venue: Paris Conference on Digital Economics, by 9 January 2027
Full paper by email (address and subject line format on https://sites.google.com/view/parisdigitaleconomics/conference-2027). No fee listed. No proceedings, so arXiv and SSRN posting is fine. See `submission/venues.md` for the next ones (ACM EC'27 on 4 February needs an anonymised copy in the EC template and a two-page summary).

## Can wait

### 10. Fix the README on `main`
- It says `make confirm` needs `make data-conf panels-conf`; it does not, because `data/derived/cohort_hour_panel.csv` is committed.
- To regenerate every number in the paper, the order is `make results-ext confirm results` (the last step of `results` reads the other two). This order is read from the Makefile and code, not run end to end; run it once before the replication package goes to a journal.
- Paste the replication section from `submission/replication_statement.md`.

### 11. JEL codes and keywords on the title page
Optional line for after the abstract, in `submission/ssrn.md`.

### 12. Open access for the journal version
GitHub's Acceptable Use Policies allow research use of public GitHub data only if resulting publications are open access. Keep the arXiv/SSRN version public, and for the journal pick one that allows posting the accepted manuscript or budget for its open-access fee.
