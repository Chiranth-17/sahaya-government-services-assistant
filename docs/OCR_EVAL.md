# Document extraction evaluation

Automatically measured on synthetic fixtures only. Exact field/value matching; accuracy = correct expected fields / total expected fields. Text parsing is NOT image OCR. No production accuracy claim is made.

Tesseract on PATH: True. Kannada/Hindi raster accuracy is unmeasured; multilingual text-parser fixtures do not measure script recognition.

| Pipeline | Document type | Language | Docs run | Skipped | Correct / expected | Extra fields | Accuracy |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| tesseract | bank_passbook | en | 1 | 0 | 2 / 3 | 0 | 66.7% |
| tesseract | id_proof | en | 1 | 0 | 4 / 4 | 0 | 100.0% |
| tesseract | income_certificate | en | 1 | 0 | 4 / 4 | 0 | 100.0% |
| tesseract | loan_offer | en | 1 | 0 | 5 / 5 | 0 | 100.0% |
| tesseract | salary_slip | en | 1 | 0 | 3 / 3 | 0 | 100.0% |
| text_parser | bank_passbook | en | 2 | 0 | 6 / 6 | 0 | 100.0% |
| text_parser | bank_passbook | hi | 2 | 0 | 6 / 6 | 0 | 100.0% |
| text_parser | bank_passbook | kn | 2 | 0 | 6 / 6 | 0 | 100.0% |
| text_parser | id_proof | en | 2 | 0 | 8 / 8 | 0 | 100.0% |
| text_parser | id_proof | hi | 2 | 0 | 8 / 8 | 0 | 100.0% |
| text_parser | id_proof | kn | 2 | 0 | 8 / 8 | 0 | 100.0% |
| text_parser | income_certificate | en | 2 | 0 | 8 / 8 | 0 | 100.0% |
| text_parser | income_certificate | hi | 2 | 0 | 8 / 8 | 0 | 100.0% |
| text_parser | income_certificate | kn | 2 | 0 | 8 / 8 | 0 | 100.0% |
| text_parser | loan_offer | en | 2 | 0 | 10 / 10 | 0 | 100.0% |
| text_parser | loan_offer | hi | 2 | 0 | 10 / 10 | 0 | 100.0% |
| text_parser | loan_offer | kn | 2 | 0 | 10 / 10 | 0 | 100.0% |
| text_parser | salary_slip | en | 2 | 0 | 6 / 6 | 0 | 100.0% |
| text_parser | salary_slip | hi | 2 | 0 | 6 / 6 | 0 | 100.0% |
| text_parser | salary_slip | kn | 2 | 0 | 6 / 6 | 0 | 100.0% |

## Limitations

- Small, clean synthetic samples are not representative of camera photos or real documents.
- Real documents require explicit consent and an independently labelled evaluation set.
