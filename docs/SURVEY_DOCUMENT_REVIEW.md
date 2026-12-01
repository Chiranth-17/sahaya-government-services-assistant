# Review of the supplied survey chart document

Source: local `data/survey/source_charts.docx` (originally supplied as *Survey Results for DTL Project.docx*). This copy is ignored by Git and excluded from the Docker build because it includes verbatim free-text answers. SHA-256: `3f9f3b5fd1a5def2e633f1a3d955459f389d0d606454e6e79d761a77a258cbf5`.

The document contains 20 Google Forms chart images and a short list of free-text answers. Each chart is a snapshot of **105 to 111 answers**, depending on the question. The document does not include row-level responses, timestamps, recruitment details, consent records, or a way to identify duplicate respondents. The free-text answers are not reproduced here.

## What the charts show

| Chart question | Displayed result | Design implication |
| --- | ---: | --- |
| Difficulties while applying for welfare (111 answered; multiple selections) | Eligibility requirements 57/111 (51.4%); website or app problems 55/111 (49.5%); required documents 52/111 (46.8%). | Keep eligibility explanations, a document checklist, and clear recovery from technical errors visible in the welfare journey. |
| Usefulness of scanning documents (111 answered) | “Very useful” 45.0% and “Useful” 44.1%, about 99/111 combined based on the displayed rounded percentages. | Keep OCR optional and require a review of each extracted field. |
| Most useful features (111 answered; multiple selections) | Eligibility guidance 62/111 (55.9%); automatic form filling 51/111 (45.9%); simple terms 47/111 (42.3%). | Prioritise guidance, reviewable field preparation, and plain explanations. These are preferences, not measured task success. |
| Trust factors (108 answered; multiple selections) | Official government information 58/108 (53.7%); no unnecessary data collection 54/108 (50.0%); clear data-use explanation 48/108 (44.4%). | Show official provenance and explain collection, retention, and deletion. |
| Occupation (111 answered) | Student 55.9%, about 62/111 from the displayed rounded percentage. | The chart snapshot includes several occupations, but is still student-heavy and does not establish the project's gig-worker target population. |

These figures are transcribed from the chart labels; the original response rows are unavailable for independent recalculation. The charts contain no direct loan or EMI questions. They cannot support claims about loan comparison needs or the accuracy of any implemented feature.

## Relationship to the later workbook

The separately supplied workbook has 6,775 rows. Its documented anomaly rule quarantines a 6,737-row repeated campaign, leaving 38 unflagged rows. See [SURVEY_FINDINGS.md](SURVEY_FINDINGS.md) for that analysis.

The chart document and workbook are **different evidence snapshots**. For example, the chart document displays 111 answers to the occupation and scanning questions, while the workbook has only 38 unflagged rows and a different distribution. The document provides no respondent identifiers or export date that would establish overlap. Do not add the counts, treat either as a representative sample, or replace one source's denominator with the other's. Both sources suggest that clear eligibility guidance, document handling, and trust cues merit testing with actual target users; neither establishes their prevalence among gig workers.
