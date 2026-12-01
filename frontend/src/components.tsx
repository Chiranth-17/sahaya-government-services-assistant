import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { useTranslation } from 'react-i18next';
import {
  AlertCircle,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronDown,
  FileText,
  Mic,
  Plus,
  ShieldCheck,
  Trash2,
  Upload,
  Volume2,
} from 'lucide-react';
import { api, ApiError } from './api';
import { sourceNeedsRechecking } from './safety';
import type {
  Checklist,
  Comparison,
  Document,
  Estimate,
  Explanation,
  Field,
  Language,
  Match,
  Offer,
  Profile,
  Review,
  SavedEstimate,
  Term,
} from './types';

export function Source({
  url,
  date,
  confidence = 'Medium',
}: {
  url: string;
  date: string;
  confidence?: string;
}) {
  const { t } = useTranslation();
  const stale = sourceNeedsRechecking(date);
  return (
    <div className="source-line">
      <ShieldCheck size={16} aria-hidden="true" />
      <a href={url} target="_blank" rel="noopener noreferrer">
        {t('sources')}
      </a>
      <span>
        {t('verified')}: {date || 'Unverified'}
      </span>
      <span className="confidence">
        {t('confidence')}: {stale ? 'Low' : confidence}
      </span>
      {stale && (
        <span className="badge amber source-warning">
          <AlertCircle size={15} />
          {t('sourceRecheck')}
        </span>
      )}
    </div>
  );
}

export function ChecklistView({ checklist }: { checklist: Checklist | null }) {
  const { t } = useTranslation();
  if (!checklist) return null;
  return (
    <section className="checklist-section">
      <div className="checklist-columns">
        <div>
          <h3>{t('documentsNeeded')}</h3>
          <ul className="document-checklist">
            {checklist.documents.map((item) => (
              <li key={item}>
                <CheckCircle2 size={18} aria-hidden="true" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h3>{t('stepGuide')}</h3>
          <ol className="guide-list">
            {checklist.steps.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </div>
      </div>
      <Source
        url={checklist.source_url}
        date={checklist.last_verified}
        confidence={checklist.confidence}
      />
    </section>
  );
}

export function WelfareTool({
  profile,
  setProfile,
  match,
  setMatch,
  onError,
}: {
  profile: Profile;
  setProfile: (value: Profile) => void;
  match: Match | null;
  setMatch: (value: Match) => void;
  onError: (e: unknown) => void;
}) {
  const { t } = useTranslation();
  const [loading, setLoading] = useState(false);
  async function submit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      setMatch(
        await api<Match>('/schemes/match', { method: 'POST', body: JSON.stringify({ profile }) }),
      );
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }
  const keys: (keyof Omit<Profile, 'age'>)[] = [
    'unorganised_worker',
    'epfo_member',
    'esic_member',
    'income_tax_payer',
  ];
  function describeRule(rule: Match['reasons'][number]['rule']) {
    const label = rule.field === 'age' ? t('age') : t(`ruleField_${rule.field}`);
    const operator =
      (
        { gte: t('ruleAtLeast'), lte: t('ruleAtMost'), eq: t('ruleEquals') } as Record<
          string,
          string
        >
      )[rule.operator] ?? rule.operator;
    const value =
      typeof rule.value === 'boolean' ? t(rule.value ? 'yes' : 'no') : String(rule.value);
    return `${label} ${operator} ${value}`;
  }
  return (
    <section className="tool-section">
      <div className="section-heading">
        <span className="icon-box">
          <ShieldCheck size={21} />
        </span>
        <h3>{t('yourProfile')}</h3>
      </div>
      <form onSubmit={(e) => void submit(e)} className="profile-form">
        <label className="field narrow">
          {t('age')}
          <input
            type="number"
            min="0"
            max="120"
            value={profile.age ?? ''}
            placeholder="—"
            onChange={(e) =>
              setProfile({ ...profile, age: e.target.value === '' ? null : Number(e.target.value) })
            }
          />
        </label>
        <div className="form-grid">
          {keys.map((key) => (
            <label className="field" key={key}>
              {t(key)}
              <select
                value={profile[key] === null ? '' : String(profile[key])}
                onChange={(e) =>
                  setProfile({
                    ...profile,
                    [key]: e.target.value === '' ? null : e.target.value === 'true',
                  })
                }
              >
                <option value="">{t('unknown')}</option>
                <option value="true">{t('yes')}</option>
                <option value="false">{t('no')}</option>
              </select>
            </label>
          ))}
        </div>
        <button className="button primary" disabled={loading}>
          {loading ? t('working') : t('checkCriteria')}
        </button>
      </form>
      {match && (
        <div className="result-card" aria-live="polite">
          <span className="eyebrow">e-Shram · {t('officialCheck')}</span>
          <h3>{match.result}</h3>
          <ul className="rule-list">
            {match.reasons.map((reason, i) => (
              <li key={reason.field + i}>
                {reason.matched === true ? <Check size={18} /> : <AlertCircle size={18} />}
                <div>
                  <strong>{reason.field.replaceAll('_', ' ')}</strong>
                  <p>{reason.reason}</p>
                  <small>
                    {t('ruleLabel')}: {describeRule(reason.rule)}
                  </small>
                  {reason.rule.status === 'conflicting' && (
                    <span className="badge amber rule-conflict">{t('ruleConflict')}</span>
                  )}
                </div>
              </li>
            ))}
          </ul>
          <p className="notice amber">{t('schemeWarning')}</p>
          <Source
            url={match.scheme.source_url}
            date={match.scheme.last_verified}
            confidence={match.confidence}
          />
        </div>
      )}
    </section>
  );
}

export function UploadPanel({
  language,
  onDocument,
  onError,
}: {
  language: Language;
  onDocument: (value: Document) => void;
  onError: (e: unknown) => void;
}) {
  const { t } = useTranslation();
  const [file, setFile] = useState<File | null>(null);
  const [documentType, setDocumentType] = useState('income_certificate');
  const [keepRaw, setKeepRaw] = useState(false);
  const [loading, setLoading] = useState(false);
  async function upload(sample = false) {
    setLoading(true);
    try {
      let chosen = file;
      if (sample) {
        const response = await fetch('/synthetic-sample.txt');
        if (!response.ok) throw new Error('The sample could not be loaded. Try again.');
        chosen = new File([await response.text()], 'synthetic-sample.txt', { type: 'text/plain' });
      }
      if (!chosen) throw new Error(t('chooseFile'));
      if (chosen.size > 5 * 1024 * 1024)
        throw new Error('This file is too large. Please choose a file under 5 MB.');
      const data = new FormData();
      data.append('file', chosen);
      data.append('document_type', sample ? 'income_certificate' : documentType);
      data.append('language', language);
      data.append('keep_raw', String(keepRaw));
      onDocument(await api<Document>('/documents', { method: 'POST', body: data }));
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }
  return (
    <section className="upload-panel">
      <div className="section-heading">
        <span className="icon-box">
          <Upload size={21} />
        </span>
        <div>
          <h3>{t('uploadTitle')}</h3>
          <p className="muted">{t('secureNote')}</p>
        </div>
      </div>
      <label className="field">
        {t('documentType')}
        <select value={documentType} onChange={(e) => setDocumentType(e.target.value)}>
          {['id_proof', 'income_certificate', 'bank_passbook', 'salary_slip', 'loan_offer'].map(
            (type) => (
              <option value={type} key={type}>
                {t(type)}
              </option>
            ),
          )}
        </select>
      </label>
      <label className="upload-zone">
        <Upload size={26} aria-hidden="true" />
        <strong>{file ? file.name : t('chooseFile')}</strong>
        <span>{t('uploadHint')}</span>
        <input
          aria-label={t('chooseFile')}
          type="file"
          accept=".txt,.png,.jpg,.jpeg,.webp,.pdf"
          capture="environment"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
        />
      </label>
      <label className="checkbox-label">
        <input type="checkbox" checked={keepRaw} onChange={(e) => setKeepRaw(e.target.checked)} />
        <span>{t('keepRaw')}</span>
      </label>
      <div className="button-row">
        <button
          className="button primary"
          disabled={!file || loading}
          onClick={() => void upload()}
        >
          {loading ? t('working') : t('upload')}
        </button>
        <button className="button secondary" disabled={loading} onClick={() => void upload(true)}>
          <FileText size={17} />
          {t('useSample')}
        </button>
      </div>
      <p className="small muted">{t('manualHint')}</p>
    </section>
  );
}

export function FieldReview({
  field,
  onUpdate,
  onError,
}: {
  field: Field;
  onUpdate: (field: Field) => void;
  onError: (e: unknown) => void;
}) {
  const { t } = useTranslation();
  const [value, setValue] = useState(field.user_corrected_value ?? field.value);
  const [loading, setLoading] = useState(false);
  const changed = value !== (field.user_corrected_value ?? field.value);
  async function confirm() {
    setLoading(true);
    try {
      onUpdate(
        await api<Field>(`/fields/${encodeURIComponent(field.id)}`, {
          method: 'PATCH',
          body: JSON.stringify({
            user_confirmed: true,
            ...(changed ? { user_corrected_value: value } : {}),
          }),
        }),
      );
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }
  return (
    <article className={`field-review ${field.user_confirmed && !changed ? 'is-confirmed' : ''}`}>
      <div className="field-review-heading">
        <h3>{field.name.replaceAll('_', ' ')}</h3>
        <span className={`badge ${field.user_confirmed && !changed ? 'green' : 'amber'}`}>
          {field.user_confirmed && !changed ? t('confirmed') : t('needsReview')} ·{' '}
          {Math.round(field.confidence * 100)}%
        </span>
      </div>
      <div className="form-grid">
        <div>
          <span className="label">{t('documentValue')}</span>
          <p className="original-value">{field.value}</p>
        </div>
        <label className="field">
          {t('formValue')}
          <input
            aria-label={`${t('formValue')}: ${field.name}`}
            value={value}
            maxLength={500}
            onChange={(e) => setValue(e.target.value)}
          />
        </label>
      </div>
      <button
        className="button secondary compact"
        disabled={loading || (field.user_confirmed && !changed)}
        onClick={() => void confirm()}
      >
        <Check size={17} />
        {loading
          ? t('working')
          : field.user_confirmed && !changed
            ? t('confirmed')
            : t('confirmField')}
      </button>
    </article>
  );
}

type SpeechRecognitionResult = { transcript: string };
type SpeechRecognitionEvent = {
  results: { [index: number]: { [index: number]: SpeechRecognitionResult } };
};
type Recognition = {
  lang: string;
  interimResults: boolean;
  onresult: ((e: SpeechRecognitionEvent) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
  start: () => void;
};
type SpeechWindow = Window & {
  SpeechRecognition?: new () => Recognition;
  webkitSpeechRecognition?: new () => Recognition;
};

export function ExplainPanel({
  language,
  terms,
  onError,
}: {
  language: Language;
  terms: Term[];
  onError: (e: unknown) => void;
}) {
  const { t } = useTranslation();
  const [question, setQuestion] = useState('');
  const [search, setSearch] = useState('');
  const [answer, setAnswer] = useState<Explanation | null>(null);
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);
  const [voiceNotice, setVoiceNotice] = useState('');
  async function explain(query = question) {
    if (!query.trim()) return;
    setLoading(true);
    try {
      setAnswer(
        await api<Explanation>('/explain', {
          method: 'POST',
          body: JSON.stringify({ question: query, language }),
        }),
      );
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }
  function voice() {
    const Speech =
      (window as SpeechWindow).SpeechRecognition ??
      (window as SpeechWindow).webkitSpeechRecognition;
    if (!Speech) {
      setVoiceNotice(t('voiceUnsupported'));
      return;
    }
    const recognition = new Speech();
    recognition.lang = { en: 'en-IN', kn: 'kn-IN', hi: 'hi-IN' }[language];
    recognition.interimResults = false;
    recognition.onresult = (e) => {
      setQuestion(e.results[0][0].transcript);
      setListening(false);
    };
    recognition.onerror = () => {
      setListening(false);
      setVoiceNotice(t('voiceUnsupported'));
    };
    recognition.onend = () => setListening(false);
    try {
      recognition.start();
      setListening(true);
      setVoiceNotice('');
    } catch {
      setVoiceNotice(t('voiceUnsupported'));
    }
  }
  function speak() {
    if (!answer || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const speech = new SpeechSynthesisUtterance(`${answer.simple_answer}. ${answer.example}`);
    speech.lang = { en: 'en-IN', kn: 'kn-IN', hi: 'hi-IN' }[language];
    window.speechSynthesis.speak(speech);
  }
  const filtered = terms
    .filter((term) =>
      `${term.term.en} ${term.term[language]}`
        .toLocaleLowerCase()
        .includes(search.toLocaleLowerCase()),
    )
    .slice(0, 16);
  return (
    <section className="explain-panel">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void explain();
        }}
      >
        <label className="field">
          {t('question')}
          <textarea
            value={question}
            maxLength={1000}
            rows={3}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={t('questionPlaceholder')}
          />
        </label>
        <div className="button-row">
          <button className="button primary" disabled={loading || !question.trim()}>
            <BookOpen size={18} />
            {loading ? t('working') : t('explain')}
          </button>
          <button type="button" className="button secondary" onClick={voice} disabled={listening}>
            <Mic size={18} />
            {listening ? t('voiceListening') : t('voice')}
          </button>
        </div>
        {voiceNotice && (
          <p className="notice" role="status">
            {voiceNotice}
          </p>
        )}
      </form>
      {answer && (
        <article className="answer-card" aria-live="polite">
          <div className="section-heading">
            <span className="icon-box">
              <BookOpen size={21} />
            </span>
            <h3>{t('explain')}</h3>
            <button className="icon-button ml-auto" aria-label={t('readAloud')} onClick={speak}>
              <Volume2 size={20} />
            </button>
          </div>
          <p className="answer-text">{answer.simple_answer}</p>
          {answer.example && (
            <div className="example">
              <strong>{t('example')}</strong>
              <p>{answer.example}</p>
            </div>
          )}
          {answer.steps.length > 0 && (
            <ol className="guide-list">
              {answer.steps.map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
          )}
          {answer.sources.map((source) => (
            <Source
              key={source.url}
              url={source.url}
              date={source.last_verified}
              confidence={answer.confidence}
            />
          ))}
          {answer.needs_native_review && <p className="small muted">{t('nativeReview')}</p>}
          <p className="small muted">{t('unofficial')}</p>
        </article>
      )}
      <div className="glossary">
        <h3>{t('glossaryTitle')}</h3>
        <p className="muted">{t('glossaryDescription')}</p>
        <label className="field">
          <span>{t('termSearch')}</span>
          <input type="search" value={search} onChange={(e) => setSearch(e.target.value)} />
        </label>
        <div className="term-chips">
          {filtered.map((term) => (
            <button
              className="term-chip"
              key={term.id}
              disabled={loading}
              onClick={() => {
                setQuestion(term.term[language] || term.term.en);
                void explain(term.id);
              }}
            >
              {term.term[language] || term.term.en}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

export function TaxTool({ onError }: { onError: (e: unknown) => void }) {
  const { t } = useTranslation();
  const [income, setIncome] = useState(240000);
  const [deductions, setDeductions] = useState(0);
  const [regime, setRegime] = useState('new');
  const [notice, setNotice] = useState('');
  const [loading, setLoading] = useState(false);
  async function submit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      await api('/estimate/tax', {
        method: 'POST',
        body: JSON.stringify({ income, deductions, regime, financial_year: '2026-27' }),
      });
      setNotice(t('taxPending'));
    } catch (err) {
      if (err instanceof ApiError && err.code === 'TAX_RULES_UNVERIFIED') setNotice(err.message);
      else onError(err);
    } finally {
      setLoading(false);
    }
  }
  return (
    <section className="tool-section">
      <h3>{t('taxEstimate')}</h3>
      <p className="notice amber">{t('taxPending')}</p>
      <form onSubmit={(e) => void submit(e)}>
        <div className="form-grid">
          <label className="field">
            {t('annualIncome')}
            <input
              type="number"
              min="0"
              max="1000000000"
              value={income}
              onChange={(e) => setIncome(Number(e.target.value))}
              required
            />
          </label>
          <label className="field">
            {t('deductions')}
            <input
              type="number"
              min="0"
              max="1000000000"
              value={deductions}
              onChange={(e) => setDeductions(Number(e.target.value))}
              required
            />
          </label>
          <label className="field">
            {t('regime')}
            <select value={regime} onChange={(e) => setRegime(e.target.value)}>
              <option value="new">{t('newRegime')}</option>
              <option value="old">{t('oldRegime')}</option>
            </select>
          </label>
          <div className="field">
            <span>{t('financialYear')}</span>
            <p className="original-value">2026–27 · {t('unverified')}</p>
          </div>
        </div>
        <button className="button primary" disabled={loading}>
          {loading ? t('working') : t('estimateTax')}
        </button>
      </form>
      {notice && (
        <p className="notice amber" role="status">
          {notice}
        </p>
      )}
      <div className="divider" />
      <h3>{t('deadlineTitle')}</h3>
      <p>{t('deadlineDescription')}</p>
      <p className="notice">{t('incomeNotEnough')}</p>
      <Source
        url="https://www.incometax.gov.in/iec/foportal/"
        date="Unverified for FY 2026–27"
        confidence="Low"
      />
    </section>
  );
}

const initialOffer: Offer = {
  name: 'Offer A',
  principal: 100000,
  annual_rate: 12,
  months: 12,
  processing_fee: 1000,
  other_charges: 0,
};
const currency = (value: number) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(value);

function OfferInputs({
  value,
  onChange,
  includeName = false,
}: {
  value: Offer;
  onChange: (value: Offer) => void;
  includeName?: boolean;
}) {
  const { t } = useTranslation();
  const inputs: {
    key: keyof Omit<Offer, 'name'>;
    label: string;
    min: number;
    max: number;
    step?: string;
  }[] = [
    { key: 'principal', label: 'principal', min: 1, max: 1000000000 },
    { key: 'annual_rate', label: 'annualRate', min: 0, max: 100, step: '0.01' },
    { key: 'months', label: 'months', min: 1, max: 600 },
    { key: 'processing_fee', label: 'processingFee', min: 0, max: 1000000000, step: '0.01' },
    { key: 'other_charges', label: 'otherCharges', min: 0, max: 1000000000, step: '0.01' },
  ];
  return (
    <div className="form-grid">
      {includeName && (
        <label className="field">
          {t('offerName')}
          <input
            value={value.name}
            maxLength={60}
            required
            onChange={(e) => onChange({ ...value, name: e.target.value })}
          />
        </label>
      )}
      {inputs.map((input) => (
        <label className="field" key={input.key}>
          {t(input.label)}
          <input
            type="number"
            value={value[input.key]}
            min={input.min}
            max={input.max}
            step={input.step ?? '1'}
            required
            onChange={(e) => onChange({ ...value, [input.key]: Number(e.target.value) })}
          />
        </label>
      ))}
    </div>
  );
}

export function LoanTool({ onError }: { onError: (e: unknown) => void }) {
  const { t } = useTranslation();
  const [offer, setOffer] = useState(initialOffer);
  const [estimate, setEstimate] = useState<Estimate | null>(null);
  const [offers, setOffers] = useState<Offer[]>([
    initialOffer,
    { ...initialOffer, name: 'Offer B', annual_rate: 10, months: 18, processing_fee: 1500 },
  ]);
  const [comparison, setComparison] = useState<Comparison | null>(null);
  const [loading, setLoading] = useState(false);
  const [initializing, setInitializing] = useState(true);
  const [restoreNotice, setRestoreNotice] = useState('');
  useEffect(() => {
    let active = true;
    void api<Review>('/review')
      .then((review) => {
        if (!active) return;
        const saved = [...review.estimates].reverse().find((item) => item.type === 'emi');
        let restored = { ...initialOffer };
        if (saved) {
          restored = { ...restored, ...saved.inputs } as Offer;
          setEstimate(saved.result as unknown as Estimate);
        }
        const allowed = ['principal', 'annual_rate', 'months', 'processing_fee'] as const;
        let applied = false;
        for (const field of review.fields) {
          if (
            saved ||
            !field.user_confirmed ||
            !allowed.includes(field.name as (typeof allowed)[number])
          )
            continue;
          const value = Number((field.user_corrected_value ?? field.value).replaceAll(',', ''));
          if (Number.isFinite(value) && value >= 0) {
            restored = { ...restored, [field.name]: value };
            applied = true;
          }
        }
        setOffer(restored);
        const compared = [...review.estimates].reverse().find((item) => item.type === 'compare');
        if (compared && Array.isArray(compared.inputs.offers)) {
          setOffers(compared.inputs.offers as Offer[]);
          setComparison(compared.result as unknown as Comparison);
        }
        if (applied) {
          setEstimate(null);
          setRestoreNotice(
            'Confirmed document fields have been added to the calculator. Check the inputs and calculate again.',
          );
        } else if (saved)
          setRestoreNotice('Your saved calculator inputs and estimate have been restored.');
      })
      .catch(() => {
        /* A fresh tool can still calculate if no saved review is available. */
      })
      .finally(() => {
        if (active) setInitializing(false);
      });
    return () => {
      active = false;
    };
  }, []);
  async function calculate(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const { name: _name, ...inputs } = offer;
      void _name;
      setEstimate(
        await api<Estimate>('/estimate/emi', { method: 'POST', body: JSON.stringify(inputs) }),
      );
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }
  async function compare(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      setComparison(
        await api<Comparison>('/estimate/compare', {
          method: 'POST',
          body: JSON.stringify({ offers }),
        }),
      );
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }
  return (
    <section className="loan-tool">
      {restoreNotice && <p className="notice">{restoreNotice}</p>}
      <h3>{t('emiTitle')}</h3>
      <p className="muted">{t('emiDescription')}</p>
      <form onSubmit={(e) => void calculate(e)}>
        <OfferInputs value={offer} onChange={setOffer} />
        <button className="button primary" disabled={loading || initializing}>
          {loading ? t('working') : t('calculate')}
        </button>
      </form>
      {estimate && (
        <article className="estimate-card" aria-live="polite">
          <span className="eyebrow">{t('indicative')}</span>
          <div className="emi-hero">
            <span>{t('monthlyEmi')}</span>
            <strong data-testid="emi-result">{currency(estimate.emi)}</strong>
            <span> / month</span>
          </div>
          <div className="estimate-stats">
            {[
              ['totalInterest', estimate.total_interest],
              ['totalPayable', estimate.total_payable],
              ['effectiveCost', estimate.effective_cost],
            ].map(([label, value]) => (
              <div key={label}>
                <span>{t(String(label))}</span>
                <strong>{currency(Number(value))}</strong>
              </div>
            ))}
          </div>
          <details>
            <summary>
              {t('showCalculation')}
              <ChevronDown size={18} />
            </summary>
            <code className="formula">{estimate.formula}</code>
            <ul>
              {estimate.assumptions.map((assumption) => (
                <li key={assumption}>{assumption}</li>
              ))}
            </ul>
          </details>
          <details>
            <summary>
              {t('schedule')}
              <ChevronDown size={18} />
            </summary>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    {['month', 'payment', 'principalPaid', 'interest', 'balance'].map((key) => (
                      <th key={key}>{t(key)}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {estimate.amortization.map((row) => (
                    <tr key={row.month}>
                      <td>{row.month}</td>
                      <td>{currency(row.payment)}</td>
                      <td>{currency(row.principal)}</td>
                      <td>{currency(row.interest)}</td>
                      <td>{currency(row.balance)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
          <Source
            url={estimate.source_url}
            date={estimate.last_verified}
            confidence={estimate.confidence}
          />
          <p className="small muted">{t('unofficial')}</p>
        </article>
      )}
      <div className="divider" />
      <h3>{t('compareTitle')}</h3>
      <p className="muted">{t('compareDescription')}</p>
      <form onSubmit={(e) => void compare(e)}>
        <div className="offers">
          {offers.map((item, index) => (
            <fieldset className="offer-panel" key={index}>
              <legend>{item.name}</legend>
              <OfferInputs
                value={item}
                includeName
                onChange={(value) =>
                  setOffers(offers.map((existing, i) => (index === i ? value : existing)))
                }
              />
              {offers.length > 1 && (
                <button
                  type="button"
                  className="button text danger"
                  onClick={() => setOffers(offers.filter((_, i) => i !== index))}
                >
                  <Trash2 size={16} />
                  {t('remove')}
                </button>
              )}
            </fieldset>
          ))}
        </div>
        <div className="button-row">
          <button className="button primary" disabled={loading}>
            {t('compare')}
          </button>
          <button
            type="button"
            className="button secondary"
            disabled={offers.length >= 3}
            onClick={() =>
              setOffers([
                ...offers,
                { ...initialOffer, name: `Offer ${String.fromCharCode(65 + offers.length)}` },
              ])
            }
          >
            <Plus size={18} />
            {t('addOffer')}
          </button>
        </div>
      </form>
      {comparison && (
        <div className="comparison-results" aria-live="polite">
          {!comparison.comparable && <p className="notice amber">{t('notComparable')}</p>}
          <p className="small">{comparison.note}</p>
          {comparison.offers.map((item, index) => (
            <article
              className={`comparison-row ${comparison.comparable && index === comparison.lowest_total_cost_index ? 'best' : ''}`}
              key={index}
            >
              <div>
                <h4>{item.name}</h4>
                {comparison.comparable && index === comparison.lowest_total_cost_index && (
                  <span className="badge green">{t('lowestCost')}</span>
                )}
              </div>
              <div>
                <span>{t('monthlyEmi')}</span>
                <strong>{currency(item.emi)}</strong>
              </div>
              <div>
                <span>{t('effectiveCost')}</span>
                <strong>{currency(item.effective_cost)}</strong>
              </div>
            </article>
          ))}
          {comparison.offers[0] && (
            <Source
              url={comparison.offers[0].source_url}
              date={comparison.offers[0].last_verified}
              confidence={comparison.offers[0].confidence}
            />
          )}
        </div>
      )}
    </section>
  );
}

export function SavedEstimates({ estimates }: { estimates: SavedEstimate[] }) {
  const { t } = useTranslation();
  const latest = [...estimates]
    .reverse()
    .filter((item, index, all) => all.findIndex((other) => other.type === item.type) === index);
  return (
    <section className="saved-estimates">
      <h3>{t('savedCalculations')}</h3>
      <p className="small muted">{t('indicative')}</p>
      {latest.length === 0 && <p className="notice">{t('noCalculations')}</p>}
      {latest.map((estimate) => (
        <article className="saved-estimate" key={estimate.type}>
          <h4>{t(estimate.type === 'emi' ? 'emiTitle' : 'compareTitle')}</h4>
          {estimate.type === 'emi' && (
            <>
              <dl className="saved-inputs">
                {Object.entries(estimate.inputs)
                  .filter(([, value]) => typeof value === 'number')
                  .map(([key, value]) => (
                    <div key={key}>
                      <dt>
                        {t(
                          (
                            {
                              principal: 'principal',
                              annual_rate: 'annualRate',
                              months: 'months',
                              processing_fee: 'processingFee',
                              other_charges: 'otherCharges',
                            } as Record<string, string>
                          )[key] ?? key,
                        )}
                      </dt>
                      <dd>{String(value)}</dd>
                    </div>
                  ))}
              </dl>
              <div className="estimate-stats">
                {[
                  ['monthlyEmi', estimate.result.emi],
                  ['totalInterest', estimate.result.total_interest],
                  ['effectiveCost', estimate.result.effective_cost],
                ].map(([key, value]) => (
                  <div key={String(key)}>
                    <span>{t(String(key))}</span>
                    <strong>{currency(Number(value))}</strong>
                  </div>
                ))}
              </div>
              <details>
                <summary>
                  {t('showCalculation')}
                  <ChevronDown size={18} />
                </summary>
                <code className="formula">{estimate.formula}</code>
                <ul>
                  {estimate.assumptions.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </details>
            </>
          )}
          {estimate.type === 'compare' &&
            Array.isArray(estimate.result.offers) &&
            estimate.result.offers.map((offer: Estimate & { name: string }, index: number) => (
              <div className="comparison-row" key={index}>
                <h4>{offer.name}</h4>
                <div>
                  <span>{t('monthlyEmi')}</span>
                  <strong>{currency(offer.emi)}</strong>
                </div>
                <div>
                  <span>{t('effectiveCost')}</span>
                  <strong>{currency(offer.effective_cost)}</strong>
                </div>
              </div>
            ))}
          {typeof estimate.result.source_url === 'string' && (
            <Source
              url={estimate.result.source_url}
              date={String(estimate.result.last_verified ?? 'Unverified')}
              confidence={String(estimate.result.confidence ?? 'Low')}
            />
          )}
        </article>
      ))}
    </section>
  );
}

export function Feedback({ onError }: { onError: (e: unknown) => void }) {
  const { t } = useTranslation();
  const [rating, setRating] = useState(4);
  const [comment, setComment] = useState('');
  const [report, setReport] = useState(false);
  const [sent, setSent] = useState(false);
  const [loading, setLoading] = useState(false);
  async function send(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      await api('/feedback', {
        method: 'POST',
        body: JSON.stringify({ rating, comment, report_wrong_information: report }),
      });
      setSent(true);
    } catch (err) {
      onError(err);
    } finally {
      setLoading(false);
    }
  }
  return (
    <section className="feedback-panel">
      <h3>{t('feedbackTitle')}</h3>
      {sent ? (
        <p className="notice green" role="status">
          {t('feedbackThanks')}
        </p>
      ) : (
        <form onSubmit={(e) => void send(e)}>
          <label className="field narrow">
            {t('rating')}
            <select value={rating} onChange={(e) => setRating(Number(e.target.value))}>
              {[1, 2, 3, 4, 5].map((n) => (
                <option key={n} value={n}>
                  {n} / 5
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            {t('comment')}
            <textarea
              maxLength={2000}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              rows={3}
            />
          </label>
          <label className="checkbox-label">
            <input type="checkbox" checked={report} onChange={(e) => setReport(e.target.checked)} />
            <span>{t('reportWrong')}</span>
          </label>
          <button className="button secondary" disabled={loading}>
            {loading ? t('working') : t('sendFeedback')}
          </button>
        </form>
      )}
    </section>
  );
}
