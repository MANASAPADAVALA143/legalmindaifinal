-- Run in Supabase SQL Editor (or via migration tool)

CREATE TABLE IF NOT EXISTS contract_reviews (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  firm_id TEXT NOT NULL,
  filename TEXT NOT NULL,
  contract_text TEXT,
  review_json JSONB NOT NULL,
  overall_risk_score INTEGER,
  overall_risk_label TEXT CHECK (overall_risk_label IN ('HIGH','MEDIUM','LOW')),
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_contract_reviews_firm_id
  ON contract_reviews(firm_id);

CREATE INDEX IF NOT EXISTS idx_contract_reviews_created_at
  ON contract_reviews(created_at DESC);

-- Storage bucket (create in Supabase Dashboard if not exists):
-- Name: contracts, Private, RLS enabled

-- Example RLS: firm members read own firm reviews (adjust to your auth model)
-- ALTER TABLE contract_reviews ENABLE ROW LEVEL SECURITY;
