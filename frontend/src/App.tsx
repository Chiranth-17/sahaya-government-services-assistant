import { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { readPreferredLanguage, savePreferredLanguage } from './i18n';
import {
  AlertCircle,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronLeft,
  CircleHelp,
  Download,
  ExternalLink,
  FileCheck2,
  HandHeart,
  HeartHandshake,
  Home,
  Languages,
  Leaf,
  ListChecks,
  LockKeyhole,
  MessageCircle,
  PanelLeftClose,
  ShieldCheck,
  Sparkles,
  Sprout,
  Trash2,
  Volume2,
  Wallet,
  X,
} from 'lucide-react';
import { api, ApiError, download, getToken, setToken } from './api';
import {
  ChecklistView,
  ExplainPanel,
  Feedback,
  FieldReview,
  LoanTool,
  SavedEstimates,
  Source,
  TaxTool,
  UploadPanel,
  WelfareTool,
} from './components';
import type {
  Checklist,
  Document,
  Field,
  Knowledge,
  Language,
  Match,
  Profile,
  Review,
  Service,
  Session,
} from './types';

const emptyProfile: Profile = {
  age: null,
  unorganised_worker: null,
  epfo_member: null,
  esic_member: null,
  income_tax_payer: null,
};
const serviceIcons = { welfare: HandHeart, tax: FileCheck2, loan: Wallet };
type View = 'home' | 'journey' | 'help' | 'privacy';

function ConsentDialog({
  open,
  language,
  setLanguage,
  onClose,
  onConfirm,
  busy,
  error,
}: {
  open: boolean;
  language: Language;
  setLanguage: (language: Language) => void;
  onClose: () => void;
  onConfirm: () => void;
  busy: boolean;
  error: string;
}) {
  const { t } = useTranslation();
  const dialog = useRef<HTMLDialogElement>(null);
  const [accepted, setAccepted] = useState(false);
  useEffect(() => {
    if (open) {
      setAccepted(false);
      dialog.current?.showModal();
    } else dialog.current?.close();
  }, [open]);
  return (
    <dialog
      ref={dialog}
      className="consent-dialog"
      onCancel={(e) => {
        if (busy) e.preventDefault();
        else onClose();
      }}
      aria-labelledby="consent-title"
    >
      <div className="dialog-content">
        <div className="dialog-top">
          <span className="icon-box large">
            <LockKeyhole size={26} />
          </span>
          <button className="icon-button" aria-label={t('close')} disabled={busy} onClick={onClose}>
            <X size={22} />
          </button>
        </div>
        <span className="eyebrow">{t('privacy')}</span>
        <h2 id="consent-title">{t('consentTitle')}</h2>
        <label className="field">
          {t('language')}
          <select value={language} onChange={(e) => setLanguage(e.target.value as Language)}>
            <option value="en">English</option>
            <option value="kn">ಕನ್ನಡ</option>
            <option value="hi">हिन्दी</option>
          </select>
        </label>
        <p>{t('consentDescription')}</p>
        <p className="small muted">{t('consentRetention')}</p>
        {error && (
          <p className="notice amber" role="alert">
            {error}
          </p>
        )}
        <label className="checkbox-label consent-checkbox">
          <input
            type="checkbox"
            checked={accepted}
            onChange={(e) => setAccepted(e.target.checked)}
          />
          <span>{t('consentCheck')}</span>
        </label>
        <div className="button-row">
          <button className="button primary" disabled={!accepted || busy} onClick={onConfirm}>
            {busy ? t('working') : t('agreeContinue')}
          </button>
          <button className="button secondary" disabled={busy} onClick={onClose}>
            {t('cancel')}
          </button>
        </div>
        <p className="small muted translation-note">{t('translationReview')}</p>
      </div>
    </dialog>
  );
}

export default function App() {
  const { t, i18n } = useTranslation();
  const [language, setLanguageState] = useState<Language>(() => readPreferredLanguage() ?? 'en');
  const [view, setView] = useState<View>('home');
  const [session, setSession] = useState<Session | null>(null);
  const [knowledge, setKnowledge] = useState<Knowledge | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [checklist, setChecklist] = useState<Checklist | null>(null);
  const [profile, setProfile] = useState<Profile>(emptyProfile);
  const [match, setMatch] = useState<Match | null>(null);
  const [health, setHealth] = useState<'checking' | 'connected' | 'disconnected'>('checking');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [consentOpen, setConsentOpen] = useState(false);
  const [pending, setPending] = useState<Service | 'help'>('welfare');
  const [reviewChecked, setReviewChecked] = useState(false);
  const [review, setReview] = useState<Review | null>(null);
  const [largeText, setLargeText] = useState(false);
  const [reading, setReading] = useState(false);
  const [mobileMenu, setMobileMenu] = useState(false);
  const errorRef = useRef<HTMLDivElement>(null);

  function setLanguage(value: Language) {
    savePreferredLanguage(value);
    setLanguageState(value);
    void i18n.changeLanguage(value);
    document.documentElement.lang = value;
  }
  function onError(e: unknown) {
    setError(
      e instanceof Error ? e.message : 'The request could not be completed. Please try again.',
    );
  }

  useEffect(() => {
    let active = true;
    void api<{ status: string }>('/health')
      .then(() => {
        if (active) setHealth('connected');
      })
      .catch(() => {
        if (active) setHealth('disconnected');
      });
    void api<Knowledge>('/knowledge')
      .then((data) => {
        if (active) setKnowledge(data);
      })
      .catch(() => {
        /* Health panel already communicates disconnection. */
      });
    if (getToken())
      void api<Session>('/sessions/current')
        .then(async (data) => {
          if (!active) return;
          setSession(data);
          if (data.profile) setProfile(data.profile);
          const preferred = readPreferredLanguage() ?? data.language;
          setLanguageState(preferred);
          void i18n.changeLanguage(preferred);
          document.documentElement.lang = preferred;
          if (data.consented) {
            const result = await api<{ documents: Document[] }>('/documents');
            if (!active) return;
            setDocuments(result.documents);
            if (data.service) setView('journey');
          }
        })
        .catch((e: unknown) => {
          if (active && e instanceof ApiError && [401, 404, 410].includes(e.status)) setToken(null);
        });
    return () => {
      active = false;
    };
  }, [i18n]);

  useEffect(() => {
    if (!session?.consented || !session.service) {
      setChecklist(null);
      return;
    }
    let active = true;
    void api<Checklist>(`/checklist/${session.service}`)
      .then((data) => {
        if (active) setChecklist(data);
      })
      .catch((e: unknown) => {
        if (active) onError(e);
      });
    return () => {
      active = false;
    };
  }, [session?.consented, session?.service]);

  useEffect(() => {
    document.documentElement.style.fontSize = largeText ? '18px' : '16px';
  }, [largeText]);
  useEffect(() => {
    if (error) errorRef.current?.focus();
  }, [error]);
  useEffect(() => {
    setReviewChecked(false);
    if (window.matchMedia('(max-width: 1000px)').matches)
      document
        .querySelector('.progress-list [aria-current="step"]')
        ?.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
  }, [session?.step]);

  useEffect(() => {
    if (!session?.consented || (session.step !== 5 && session.step !== 6)) {
      setReview(null);
      return;
    }
    let active = true;
    void api<Review>('/review')
      .then((data) => {
        if (!active) return;
        setReview(data);
        if (data.profile) setProfile(data.profile);
      })
      .catch((e: unknown) => {
        if (active) onError(e);
      });
    return () => {
      active = false;
    };
  }, [session?.consented, session?.step]);

  async function activateService(service: Service) {
    let updated = await api<Session>('/journey', {
      method: 'PATCH',
      body: JSON.stringify({ service, step: 0 }),
    });
    updated = await api<Session>('/journey', {
      method: 'PATCH',
      body: JSON.stringify({ service, step: 1 }),
    });
    setSession(updated);
    setView('journey');
    setMatch(null);
    setReviewChecked(false);
    setError('');
    setNotice('');
    setMobileMenu(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
  async function startService(service: Service) {
    if (!session?.consented) {
      setPending(service);
      setConsentOpen(true);
      return;
    }
    if (session.service === service) {
      setView('journey');
      setMobileMenu(false);
      return;
    }
    setBusy(true);
    try {
      await activateService(service);
    } catch (e) {
      onError(e);
    } finally {
      setBusy(false);
    }
  }
  async function acceptConsent() {
    setBusy(true);
    try {
      let current = session;
      if (!current) {
        current = await api<Session>('/sessions', {
          method: 'POST',
          body: JSON.stringify({ language }),
        });
        setToken(current.session_id);
        setSession(current);
      }
      await api('/consent', {
        method: 'POST',
        body: JSON.stringify({ accepted: true, purpose: 'document_assistance', language }),
      });
      const updated = await api<Session>('/sessions/current');
      setSession(updated);
      if (pending === 'help') setView('help');
      else await activateService(pending);
      setConsentOpen(false);
    } catch (e) {
      onError(e);
    } finally {
      setBusy(false);
    }
  }
  function openHelp() {
    setMobileMenu(false);
    if (session?.consented) setView('help');
    else {
      setPending('help');
      setConsentOpen(true);
    }
  }
  async function goStep(step: number) {
    if (!session?.service) return;
    setBusy(true);
    setError('');
    try {
      if (
        session.service === 'welfare' &&
        ((session.step === 1 && step === 2) || (session.step === 4 && step === 5))
      ) {
        setMatch(
          await api<Match>('/schemes/match', { method: 'POST', body: JSON.stringify({ profile }) }),
        );
      }
      const updated = await api<Session>('/journey', {
        method: 'PATCH',
        body: JSON.stringify({
          service: session.service,
          step,
          ...(step === 6 ? { review_confirmed: reviewChecked } : {}),
        }),
      });
      setSession(updated);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (e) {
      onError(e);
    } finally {
      setBusy(false);
    }
  }
  function addDocument(document: Document) {
    setDocuments((existing) => [
      ...existing.filter((item) => item.document_id !== document.document_id),
      document,
    ]);
    setReviewChecked(false);
    setReview(null);
    setNotice('');
    if (session) setSession({ ...session, review_confirmed: false });
  }
  function updateField(field: Field) {
    setDocuments((existing) =>
      existing.map((doc) => ({
        ...doc,
        fields: doc.fields.map((item) => (item.id === field.id ? field : item)),
      })),
    );
    if (field.user_confirmed && field.name === 'age') {
      const age = Number(field.user_corrected_value ?? field.value);
      if (Number.isInteger(age) && age >= 0 && age <= 120)
        setProfile((current) => ({ ...current, age }));
    }
    setReviewChecked(false);
  }
  async function deleteData() {
    if (!window.confirm(t('deleteConfirm'))) return;
    setBusy(true);
    try {
      await api('/sessions/current', { method: 'DELETE' });
      setToken(null);
      setSession(null);
      setDocuments([]);
      setProfile(emptyProfile);
      setMatch(null);
      setReviewChecked(false);
      setNotice(t('deleted'));
      setError('');
      setView('privacy');
    } catch (e) {
      onError(e);
    } finally {
      setBusy(false);
    }
  }
  async function proceed() {
    setBusy(true);
    // Open synchronously to retain user activation, then navigate only to the server allow-listed URL.
    const officialTab = window.open('about:blank', '_blank');
    if (officialTab) officialTab.opener = null;
    try {
      const result = await api<{ official_url: string }>('/proceed', {
        method: 'POST',
        body: JSON.stringify({ review_confirmed: true }),
      });
      const url = new URL(result.official_url);
      if (
        url.protocol !== 'https:' ||
        ![
          'register.eshram.gov.in',
          'eshram.gov.in',
          'www.incometax.gov.in',
          'www.rbi.org.in',
          'rbi.org.in',
        ].includes(url.hostname)
      )
        throw new Error('The official link could not be verified. Please report this issue.');
      if (officialTab) officialTab.location.href = url.href;
      else
        setNotice(
          `Your browser blocked the new tab. Allow pop-ups for Sahaya and try again. Official source: ${url.hostname}`,
        );
    } catch (e) {
      officialTab?.close();
      onError(e);
    } finally {
      setBusy(false);
    }
  }
  function readAloud() {
    if (!('speechSynthesis' in window)) {
      setNotice('Read aloud is unavailable in this browser.');
      return;
    }
    window.speechSynthesis.cancel();
    if (reading) {
      setReading(false);
      return;
    }
    const text = document.querySelector('main')?.innerText ?? t('heroDescription');
    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = { en: 'en-IN', kn: 'kn-IN', hi: 'hi-IN' }[language];
    speech.onend = () => setReading(false);
    speech.onerror = () => setReading(false);
    window.speechSynthesis.speak(speech);
    setReading(true);
  }
  const fields = documents.flatMap((doc) => doc.fields);
  const unconfirmed = fields.some((field) => !field.user_confirmed);
  const currentService = session?.service ?? 'welfare';
  const step = session?.step ?? 0;
  const CurrentIcon = serviceIcons[currentService];

  const navigation = (
    <>
      <button
        className={`nav-link ${view === 'home' ? 'active' : ''}`}
        onClick={() => {
          setView('home');
          setMobileMenu(false);
        }}
      >
        <Home size={20} />
        {t('home')}
      </button>
      <span className="nav-label">{t('services')}</span>
      {(['welfare', 'tax', 'loan'] as Service[]).map((service) => {
        const Icon = serviceIcons[service];
        return (
          <button
            className={`nav-link ${view === 'journey' && currentService === service ? 'active' : ''}`}
            key={service}
            disabled={busy}
            onClick={() => void startService(service)}
          >
            <Icon size={20} />
            {t(service)}
          </button>
        );
      })}
      <div className="nav-divider" />
      <button className={`nav-link ${view === 'help' ? 'active' : ''}`} onClick={openHelp}>
        <CircleHelp size={20} />
        {t('help')}
      </button>
      <button
        className={`nav-link ${view === 'privacy' ? 'active' : ''}`}
        onClick={() => {
          setView('privacy');
          setMobileMenu(false);
        }}
      >
        <ShieldCheck size={20} />
        {t('privacy')}
      </button>
    </>
  );

  return (
    <div className="app-shell">
      <a className="skip-link" href="#main-content">
        {t('skipToContent')}
      </a>
      <aside className="sidebar">
        <button className="brand" aria-label={t('homeLabel')} onClick={() => setView('home')}>
          <span className="brand-mark">
            <Sprout size={28} strokeWidth={1.8} />
          </span>
          <span>
            Sahaya<span className="brand-local">ಸಹಾಯ · सहायता</span>
          </span>
        </button>
        <p className="brand-tagline">{t('tagline')}</p>
        <nav aria-label={t('mainNavigation')}>{navigation}</nav>
        <div className="sidebar-note">
          <span className="tiny-seal">
            <HeartHandshake size={24} />
          </span>
          <strong>{t('trustTitle')}</strong>
          <p>{t('trustDescription')}</p>
          <span className="small">{t('independent')}</span>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <button className="mobile-brand" onClick={() => setView('home')}>
            <span className="brand-mark">
              <Sprout size={22} />
            </span>
            Sahaya
          </button>
          <span className="topbar-description">{t('independent')}</span>
          <div className="topbar-actions">
            <label className="language-control">
              <Languages size={18} aria-hidden="true" />
              <span className="sr-only">{t('language')}</span>
              <select
                aria-label={t('language')}
                value={language}
                onChange={(e) => setLanguage(e.target.value as Language)}
              >
                <option value="en">English</option>
                <option value="kn">ಕನ್ನಡ</option>
                <option value="hi">हिन्दी</option>
              </select>
            </label>
            <button
              className={`icon-button font-button ${largeText ? 'selected' : ''}`}
              aria-label={t('fontSize')}
              aria-pressed={largeText}
              onClick={() => setLargeText(!largeText)}
            >
              A<span>+</span>
            </button>
            <button
              className={`icon-button ${reading ? 'selected' : ''}`}
              aria-label={reading ? t('stopReading') : t('readAloud')}
              onClick={readAloud}
            >
              <Volume2 size={20} />
            </button>
            <button
              className="icon-button menu-button"
              aria-label={t('toggleNavigation')}
              aria-expanded={mobileMenu}
              onClick={() => setMobileMenu(!mobileMenu)}
            >
              <PanelLeftClose size={21} />
            </button>
          </div>
        </header>
        {mobileMenu && (
          <nav className="mobile-nav" aria-label={t('mobileNavigation')}>
            {navigation}
          </nav>
        )}
        <main
          id="main-content"
          className={`main-content ${view === 'journey' ? 'journey-main' : ''}`}
        >
          <div className="page-topline">
            <span className="breadcrumb">
              {view === 'journey'
                ? t(currentService)
                : t(view === 'home' ? 'home' : view === 'help' ? 'help' : 'privacy')}
            </span>
            <span className={`health ${health}`}>
              <span aria-hidden="true" />
              {t(health)}
            </span>
          </div>
          {error && (
            <div className="error-banner" role="alert" tabIndex={-1} ref={errorRef}>
              <AlertCircle size={21} />
              <div>
                <strong>{t('errorTitle')}</strong>
                <p>{error}</p>
              </div>
              <button className="icon-button" aria-label={t('close')} onClick={() => setError('')}>
                <X size={18} />
              </button>
            </div>
          )}
          {notice && (
            <div className="notice green" role="status">
              {notice}
              <button className="icon-button" aria-label={t('close')} onClick={() => setNotice('')}>
                <X size={16} />
              </button>
            </div>
          )}

          {view === 'home' && (
            <>
              <section className="hero">
                <div className="hero-copy">
                  <span className="eyebrow">
                    <span className="short-line" />
                    {t('eyebrow')}
                  </span>
                  <h1>
                    {t('heroTitle')
                      .split('\n')
                      .map((line, index) => (
                        <span className={index ? 'serif-line' : ''} key={line}>
                          {line}
                        </span>
                      ))}
                  </h1>
                  <p>{t('heroDescription')}</p>
                  <div className="hero-footnote">
                    <ShieldCheck size={17} />
                    <span>{t('trustOne')}</span>
                    <span className="hero-footnote-divider" />
                    <span>English · ಕನ್ನಡ · हिन्दी</span>
                  </div>
                </div>
                <div className="hero-graphic" aria-hidden="true">
                  <div className="graphic-ring ring-one" />
                  <div className="graphic-ring ring-two" />
                  <div className="graphic-card graphic-document">
                    <div className="graphic-card-top">
                      <FileCheck2 size={28} />
                      <span className="graphic-check">
                        <Check size={16} />
                      </span>
                    </div>
                    <span className="graphic-line wide" />
                    <span className="graphic-line" />
                    <div className="graphic-dots">
                      <span />
                      <span />
                      <span />
                    </div>
                  </div>
                  <div className="graphic-card graphic-message">
                    <MessageCircle size={23} />
                    <span>{t('oneStepAtTime')}</span>
                    <span className="graphic-line" />
                  </div>
                  <span className="graphic-leaf">
                    <Leaf size={24} />
                  </span>
                  <span className="graphic-spark">
                    <Sparkles size={22} />
                  </span>
                </div>
              </section>
              <section className="services-section" aria-labelledby="services-heading">
                <div className="section-intro">
                  <div>
                    <h2 id="services-heading">{t('chooseService')}</h2>
                    <p>{t('chooseDescription')}</p>
                  </div>
                  <span className="section-caption">{t('threeWays')}</span>
                </div>
                <div className="service-list">
                  {(['welfare', 'tax', 'loan'] as Service[]).map((service) => {
                    const Icon = serviceIcons[service];
                    return (
                      <article className={`service-card ${service}`} key={service}>
                        <div className="service-card-top">
                          <span className="service-icon">
                            <Icon size={28} strokeWidth={1.6} />
                          </span>
                          <span className="service-tag">{t(`${service}Tag`)}</span>
                        </div>
                        <h3>{t(service)}</h3>
                        <p>{t(`${service}Description`)}</p>
                        <button
                          className="button service-start"
                          disabled={busy}
                          onClick={() => void startService(service)}
                        >
                          {t('getStarted')}
                          <span className="service-button-icon">
                            <PlusMark />
                          </span>
                        </button>
                      </article>
                    );
                  })}
                </div>
              </section>
              <div className="home-bottom">
                <section className="assistant-card">
                  <div className="assistant-symbol">
                    <Sparkles size={26} />
                  </div>
                  <div>
                    <span className="eyebrow">{t('assistantLabel')}</span>
                    <h2>{t('assistantTitle')}</h2>
                    <p>{t('assistantDescription')}</p>
                    <button className="button light" onClick={openHelp}>
                      <MessageCircle size={18} />
                      {t('askQuestion')}
                    </button>
                  </div>
                  <div className="assistant-decoration" aria-hidden="true">
                    <span />
                    <span />
                    <span />
                  </div>
                </section>
                <section className="trust-card">
                  <h3>
                    <ShieldCheck size={21} />
                    {t('trustTitle')}
                  </h3>
                  <ul>
                    {['trustOne', 'trustTwo', 'trustThree'].map((key) => (
                      <li key={key}>
                        <Check size={17} />
                        {t(key)}
                      </li>
                    ))}
                  </ul>
                  <button className="text-link" onClick={() => setView('privacy')}>
                    {t('privacy')}
                  </button>
                </section>
              </div>
              <p className="sample-note">
                <FileTextIcon />
                {t('sampleHint')}
              </p>
            </>
          )}

          {view === 'journey' && session?.service && (
            <div className="journey-layout">
              <aside className="journey-rail">
                <button className="text-link back-link" onClick={() => setView('home')}>
                  <ChevronLeft size={17} />
                  {t('backHome')}
                </button>
                <span className="eyebrow">{t('journey')}</span>
                <h2>{t(currentService)}</h2>
                <ol className="progress-list">
                  {Array.from({ length: 7 }, (_, index) => (
                    <li
                      className={`${index === step ? 'current' : index < step ? 'complete' : ''}`}
                      key={index}
                    >
                      <button
                        disabled={busy || index > step || index === 0}
                        onClick={() => void goStep(index)}
                        aria-current={index === step ? 'step' : undefined}
                        aria-label={t(`step${index}`)}
                      >
                        <span className="step-circle">
                          {index < step ? <Check size={15} /> : index + 1}
                        </span>
                        <span>{t(`step${index}`)}</span>
                      </button>
                    </li>
                  ))}
                </ol>
                <div className="rail-note">
                  <LockKeyhole size={18} />
                  <p>{t('trustDescription')}</p>
                </div>
              </aside>
              <div className="journey-body">
                <div className="journey-header">
                  <span className="badge green">
                    <CurrentIcon size={15} />
                    {t('stepCount', { current: step + 1 })}
                  </span>
                  <h1>
                    {t(
                      (
                        {
                          0: 'chooseService',
                          1: 'detailsTitle',
                          2: 'extractionTitle',
                          3: 'understandTitle',
                          4: 'assistanceTitle',
                          5: 'reviewTitle',
                          6: 'proceedTitle',
                        } as Record<number, string>
                      )[step],
                    )}
                  </h1>
                  <p>
                    {t(
                      (
                        {
                          0: 'chooseDescription',
                          1: 'detailsDescription',
                          2: 'extractionDescription',
                          3: 'understandDescription',
                          4:
                            currentService === 'welfare'
                              ? 'welfareDescription'
                              : currentService === 'tax'
                                ? 'taxDescription'
                                : 'loanDescription',
                          5: 'reviewDescription',
                          6: 'proceedDescription',
                        } as Record<number, string>
                      )[step],
                    )}
                  </p>
                </div>
                <div className="journey-content">
                  {step === 0 && (
                    <button
                      className="button primary"
                      disabled={busy}
                      onClick={() => void goStep(1)}
                    >
                      {t('continue')}
                    </button>
                  )}
                  {step === 1 && (
                    <>
                      {currentService === 'welfare' && (
                        <WelfareTool
                          profile={profile}
                          setProfile={setProfile}
                          match={match}
                          setMatch={setMatch}
                          onError={onError}
                        />
                      )}
                      {currentService === 'tax' && (
                        <>
                          <p className="notice">{t('incomeNotEnough')}</p>
                          <TaxTool onError={onError} />
                        </>
                      )}
                      {currentService === 'loan' && <LoanTool onError={onError} />}
                      <UploadPanel language={language} onDocument={addDocument} onError={onError} />
                      {documents.length > 0 && (
                        <p className="notice green">
                          <CheckCircle2 size={18} />
                          {documents.length} document(s) extracted. Continue to review each field.
                        </p>
                      )}
                    </>
                  )}
                  {step === 2 && (
                    <>
                      {fields.length ? (
                        <>
                          <p className="notice">{t('maskedHint')}</p>
                          <div className="field-reviews">
                            {fields.map((field) => (
                              <FieldReview
                                key={field.id}
                                field={field}
                                onUpdate={updateField}
                                onError={onError}
                              />
                            ))}
                          </div>
                        </>
                      ) : (
                        <div className="empty-state">
                          <ListChecks size={36} />
                          <p>{t('noDocuments')}</p>
                        </div>
                      )}
                    </>
                  )}
                  {step === 3 && (
                    <ExplainPanel
                      language={language}
                      terms={knowledge?.glossary ?? []}
                      onError={onError}
                    />
                  )}
                  {step === 4 && (
                    <>
                      {currentService === 'welfare' && (
                        <WelfareTool
                          profile={profile}
                          setProfile={setProfile}
                          match={match}
                          setMatch={setMatch}
                          onError={onError}
                        />
                      )}
                      {currentService === 'tax' && <TaxTool onError={onError} />}
                      {currentService === 'loan' && <LoanTool onError={onError} />}
                      <ChecklistView checklist={checklist} />
                    </>
                  )}
                  {step === 5 && (
                    <>
                      {!review && (
                        <p role="status" className="muted">
                          {t('working')}
                        </p>
                      )}
                      {unconfirmed && <p className="notice amber">{t('unconfirmedWarning')}</p>}
                      {fields.filter((field) => field.user_confirmed).length ? (
                        <div className="review-table">
                          <div className="review-table-head">
                            <span>{t('documentValue')}</span>
                            <span>{t('formValue')}</span>
                          </div>
                          {fields
                            .filter((field) => field.user_confirmed)
                            .map((field) => (
                              <div className="review-row" key={field.id}>
                                <div>
                                  <span>{field.name.replaceAll('_', ' ')}</span>
                                  <strong>{field.value}</strong>
                                </div>
                                <div>
                                  <CheckCircle2 size={17} />
                                  <strong>{field.user_corrected_value ?? field.value}</strong>
                                </div>
                              </div>
                            ))}
                        </div>
                      ) : (
                        <p className="notice">{t('noFields')}</p>
                      )}
                      {currentService === 'welfare' && (
                        <div className="manual-summary">
                          <h3>{t('yourProfile')}</h3>
                          <dl>
                            {Object.entries(profile).map(([key, value]) => (
                              <div key={key}>
                                <dt>{t(key)}</dt>
                                <dd>
                                  {value === null
                                    ? t('unknown')
                                    : typeof value === 'boolean'
                                      ? t(value ? 'yes' : 'no')
                                      : value}
                                </dd>
                              </div>
                            ))}
                          </dl>
                          {match && (
                            <p>
                              <strong>{match.result}</strong> · {t('officialCheck')}
                            </p>
                          )}
                        </div>
                      )}
                      {currentService === 'loan' && review && (
                        <SavedEstimates estimates={review.estimates} />
                      )}
                      <ChecklistView checklist={checklist} />
                      <label className="checkbox-label review-checkbox">
                        <input
                          type="checkbox"
                          checked={reviewChecked}
                          disabled={unconfirmed || !review}
                          onChange={(e) => setReviewChecked(e.target.checked)}
                        />
                        <span>{t('reviewCheck')}</span>
                      </label>
                    </>
                  )}
                  {step === 6 && (
                    <>
                      <div className="proceed-success">
                        <span className="success-seal">
                          <Check size={34} />
                        </span>
                        <div>
                          <h3>{t('trustTitle')}</h3>
                          <p>{t('trustOne')}</p>
                        </div>
                      </div>
                      <div className="button-row">
                        <button
                          className="button primary"
                          disabled={busy}
                          onClick={() => void proceed()}
                        >
                          <ExternalLink size={18} />
                          {t('openOfficial')}
                        </button>
                        <button
                          className="button secondary"
                          onClick={() =>
                            void download('/summary.pdf', 'sahaya-summary.pdf').catch(onError)
                          }
                        >
                          <Download size={18} />
                          {t('downloadSummary')}
                        </button>
                      </div>
                      {checklist && (
                        <Source
                          url={checklist.source_url}
                          date={checklist.last_verified}
                          confidence={checklist.confidence}
                        />
                      )}
                      <Feedback onError={onError} />
                    </>
                  )}
                  {step > 0 && step < 6 && (
                    <div className="journey-footer">
                      <button
                        className="button secondary"
                        disabled={busy}
                        onClick={() => (step === 1 ? setView('home') : void goStep(step - 1))}
                      >
                        <ChevronLeft size={17} />
                        {t('back')}
                      </button>
                      <button
                        className="button primary"
                        disabled={
                          busy || (step === 5 && (!reviewChecked || unconfirmed || !review))
                        }
                        onClick={() => void goStep(step + 1)}
                      >
                        {busy ? t('working') : step === 5 ? t('completeReview') : t('continue')}
                      </button>
                    </div>
                  )}
                </div>
                <p className="journey-disclaimer">
                  <ShieldCheck size={16} />
                  {t('unofficial')}
                </p>
              </div>
            </div>
          )}

          {view === 'help' && (
            <>
              <div className="page-heading">
                <span className="eyebrow">{t('assistantLabel')}</span>
                <h1>{t('understandTitle')}</h1>
                <p>{t('understandDescription')}</p>
              </div>
              {session?.consented ? (
                <div className="standalone-panel">
                  <ExplainPanel
                    language={language}
                    terms={knowledge?.glossary ?? []}
                    onError={onError}
                  />
                </div>
              ) : (
                <button className="button primary" onClick={openHelp}>
                  {t('getStarted')}
                </button>
              )}
            </>
          )}
          {view === 'privacy' && (
            <>
              <div className="page-heading">
                <span className="eyebrow">{t('privacy')}</span>
                <h1>{t('privacyTitle')}</h1>
                <p>{t('privacyDescription')}</p>
              </div>
              <section className="standalone-panel privacy-panel">
                <ShieldCheck size={36} />
                <h2>{t('trustTitle')}</h2>
                <p>{t('consentDescription')}</p>
                <p>{t('consentRetention')}</p>
                {session ? (
                  <div className="privacy-actions">
                    {session.consented && (
                      <button
                        className="button secondary"
                        onClick={() =>
                          void download('/consent/export', 'sahaya-consent.json').catch(onError)
                        }
                      >
                        <Download size={18} />
                        {t('exportConsent')}
                      </button>
                    )}
                    <button
                      className="button danger-outline"
                      disabled={busy}
                      onClick={() => void deleteData()}
                    >
                      <Trash2 size={18} />
                      {t('deleteData')}
                    </button>
                  </div>
                ) : (
                  <p className="notice">{t('noSession')}</p>
                )}
                <p className="small muted">{t('translationReview')}</p>
              </section>
            </>
          )}
          <footer className="page-footer">
            <span>
              <Sprout size={17} />
              {t('footer')}
            </span>
            <span>{t('unofficial')}</span>
          </footer>
        </main>
      </div>
      <ConsentDialog
        open={consentOpen}
        language={language}
        setLanguage={setLanguage}
        onClose={() => setConsentOpen(false)}
        onConfirm={() => void acceptConsent()}
        busy={busy}
        error={error}
      />
    </div>
  );
}

function PlusMark() {
  return <span aria-hidden="true">+</span>;
}
function FileTextIcon() {
  return <BookOpen size={17} aria-hidden="true" />;
}
