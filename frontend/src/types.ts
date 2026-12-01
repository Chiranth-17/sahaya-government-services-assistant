export type Language = 'en' | 'kn' | 'hi';
export type Service = 'welfare' | 'tax' | 'loan';
export type Session = {
  session_id: string;
  language: Language;
  service: Service | null;
  step: number;
  consented: boolean;
  review_confirmed: boolean;
  profile?: Profile | null;
};

export type SavedEstimate = {
  type: string;
  inputs: Record<string, unknown>;
  formula: string;
  assumptions: string[];
  result: Record<string, unknown>;
};

export type Review = {
  fields: Field[];
  profile: Profile | null;
  estimates: SavedEstimate[];
  checklist: Checklist;
  review_confirmed: boolean;
  step: number;
};
export type Field = {
  id: string;
  name: string;
  value: string;
  confidence: number;
  needs_review: boolean;
  user_confirmed: boolean;
  user_corrected_value: string | null;
};
export type Document = {
  document_id: string;
  status: string;
  document_type?: string;
  fields: Field[];
};
export type Localized = { en: string; kn: string; hi: string };
export type Term = {
  id: string;
  term: Localized;
  definition: Localized;
  example: Localized;
  source_url: string;
  last_verified: string;
  needs_native_review: boolean;
};
export type Knowledge = {
  glossary: Term[];
  tax: { deadlines?: unknown[] };
  scheme: { name: string; plain_summary?: Localized; source_url: string; last_verified: string };
  loans: { source_url: string; last_verified: string };
};
export type Checklist = {
  service: Service;
  documents: string[];
  steps: string[];
  official_url: string;
  source_url: string;
  last_verified: string;
  confidence: string;
};
export type Explanation = {
  simple_answer: string;
  example: string;
  steps: string[];
  sources: { title: string; url: string; last_verified: string }[];
  confidence: string;
  needs_official_check: boolean;
  needs_native_review: boolean;
  provider: string;
  latency_ms: number;
};
export type Profile = {
  age: number | null;
  unorganised_worker: boolean | null;
  epfo_member: boolean | null;
  esic_member: boolean | null;
  income_tax_payer: boolean | null;
};
export type Match = {
  result: string;
  reasons: {
    field: string;
    rule: {
      field: string;
      operator: string;
      value: number | boolean | string;
      status?: string;
      description: string;
    };
    reason: string;
    matched: boolean | null;
  }[];
  confidence: string;
  needs_official_check: boolean;
  scheme: Knowledge['scheme'];
};
export type Offer = {
  name: string;
  principal: number;
  annual_rate: number;
  months: number;
  processing_fee: number;
  other_charges: number;
};
export type Estimate = {
  emi: number;
  total_interest: number;
  total_payable: number;
  effective_cost: number;
  formula: string;
  inputs: Offer;
  assumptions: string[];
  amortization: {
    month: number;
    payment: number;
    principal: number;
    interest: number;
    balance: number;
  }[];
  source_url: string;
  last_verified: string;
  confidence: string;
};
export type Comparison = {
  offers: (Estimate & { name: string })[];
  lowest_total_cost_index: number;
  comparable: boolean;
  note: string;
};
