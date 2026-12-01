# Frontend/backend contract

All routes below use `/api`. JSON unless noted. Backend runs on 8000; Vite on 5178 proxies `/api`.
Errors: `{error:{code,message,request_id}}`. Personal endpoints require header `X-Session-ID` containing the opaque capability returned by POST /sessions. Do not put this token in URLs. Store only the token in sessionStorage (never extracted fields). All personal endpoints except consent require consent.

- GET /health -> `{status:"ok",ocr_available:boolean,llm_provider:"grounded-local",version:"1.0.0"}`
- POST /sessions `{language:"en"|"kn"|"hi"}` -> `{session_id,language,service:null,step:0,consented:false}`
- GET /sessions/current -> `{session_id,language,service,step,consented,review_confirmed}` (consent not needed)
- POST /consent `{accepted:true,purpose:"document_assistance",language}` -> `{consented:true}`
- GET /consent/export -> JSON consent receipt download
- DELETE /sessions/current -> `{deleted:true}`
- GET /knowledge -> `{scheme: {...}, tax:{...},loans:{...},glossary:[...]}`. Each glossary entry has id,term:{en,kn,hi},definition:{en,kn,hi},example:{en,kn,hi},source_url,last_verified,needs_native_review. Scheme fields defined in brief. Read-only no consent.
- POST /schemes/match `{profile:{age:number|null,unorganised_worker:boolean|null,epfo_member:boolean|null,esic_member:boolean|null,income_tax_payer:boolean|null}}` -> `{groups:{likely_match:[],needs_more_information:[],does_not_appear_to_match:[]},result:"Likely match"|"Needs more information"|"Does not appear to match",reasons:[{field,rule,reason,matched:boolean|null}],scheme,confidence,needs_official_check:true}`. Schemes marked Unverified/conflicting always need official check. No approval decisions.
- GET /checklist/{welfare|tax|loan} -> `{service,documents:[string],steps:[string],official_url,source_url,last_verified,confidence}`
- POST /documents multipart `file`, `document_type` (id_proof|income_certificate|bank_passbook|salary_slip|loan_offer), `language` (en|kn|hi), `keep_raw` false by default -> `{document_id,status,fields:[{id,name,value,confidence,needs_review,user_confirmed,user_corrected_value:null}]}`. Types: .txt (synthetic), .png/.jpg/.webp, .pdf. Max 5MB. Values are masked for identifiers. Never auto-confirm. Missing Tesseract returns a plain 503 error, synthetic text samples still work. Browser gets fields directly; GET /documents/{id}/fields returns same object.
- GET /documents -> `{documents:[{document_id,status,document_type,fields:[...]}]}`
- PATCH /fields/{id} `{user_confirmed:true,user_corrected_value?:string}` -> updated field. Confirmed edits override extracted values. Each field explicit confirmation.
- POST /explain `{question,language}` -> `{simple_answer,example,steps:[],sources:[{title,url,last_verified}],confidence:"High"|"Medium"|"Low",needs_official_check:boolean,needs_native_review:boolean,provider,latency_ms}`. Unknown query safe fallback with official link. Exact glossary term IDs can be used as question.
- POST /estimate/emi `{principal:number,annual_rate:number,months:integer,processing_fee:number,other_charges:number}` -> `{label:"Indicative estimate",emi,total_interest,total_payable,effective_cost,formula,inputs,assumptions:[],amortization:[{month,payment,principal,interest,balance}],source_url,last_verified,confidence}`. Amounts numeric, INR. Principal >0 <=1e9; rate 0..100; months 1..600; fees >=0 <=1e9. Effective cost = total repayments + fees (not APR).
- POST /estimate/compare `{offers:[{name,principal,annual_rate,months,processing_fee,other_charges},...]}` (1..3) -> `{offers:[{name,...estimate}],lowest_total_cost_index:number,comparable:boolean,note}`. Different principals marked non-comparable.
- POST /estimate/tax `{income:number,deductions:number,financial_year:"2026-27",regime:"new"|"old"}` -> 409 `{error:{code:"TAX_RULES_UNVERIFIED",message:...}}` while numeric tax rules are TODO. UI show honest unavailable state, official link and concepts; no fake estimate.
- PATCH /journey `{service:"welfare"|"tax"|"loan",step:number,review_confirmed?:boolean}` -> session object. 0 Choose,1 Add details,2 Extract,3 Understand,4 Assist,5 Review,6 Proceed. Can move forward max one step; back allowed. Step6 needs explicit review_confirmed and all uploaded fields confirmed. Service change resets step 0 and review. On manual path step2 says no document uploaded, can continue. On entering review show all confirmed values via /review.
- GET /review -> `{fields:[...confirmed fields],checklist:{...},review_confirmed,step}`
- POST /proceed `{review_confirmed:true}` -> `{official_url}` only when session.step=6 and all fields confirmed. URL is server allow-listed. Frontend opens only this URL; never opens arbitrary user URL.
- GET /summary.pdf -> PDF download of masked confirmed fields, checklist and disclaimer, available only after completed review (step 6).
- POST /feedback `{rating:1..5,comment:string,report_wrong_information:boolean}` -> `{received:true}`

Frontend initial screen should show recognizable service dashboard before consent; starting a service opens language/explicit consent flow. Persist consent only on server. Every request error should be actionable. All explanations and estimate cards have sources/date/confidence and unofficial note. Review needs per-field confirmations plus whole-form checkbox. Session resume reads server state and documents, never assumes consent from local storage.
