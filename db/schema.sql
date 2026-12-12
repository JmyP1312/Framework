PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS policies (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS claims (
    id TEXT PRIMARY KEY,
    claimant TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT NOT NULL,
    policy_type TEXT NOT NULL REFERENCES policies(code),
    incident_date TEXT NOT NULL,
    incident_address TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN ('new', 'review', 'need_info', 'approved', 'rejected', 'paid')
    ),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
    amount REAL NOT NULL CHECK (amount > 0),
    paid_at TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(status);
CREATE INDEX IF NOT EXISTS idx_claims_policy_type ON claims(policy_type);
CREATE INDEX IF NOT EXISTS idx_payments_claim_id ON payments(claim_id);

INSERT OR IGNORE INTO policies (code, name, description) VALUES
    ('auto', 'Автострахование', 'Страхование транспортных средств и ответственности водителей.'),
    ('property', 'Страхование имущества', 'Защита жилого и личного имущества от ущерба.'),
    ('health', 'Страхование здоровья', 'Страхование расходов на медицинскую помощь.'),
    ('travel', 'Страхование путешествий', 'Защита от непредвиденных расходов во время поездок.');
