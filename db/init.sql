CREATE TABLE users (
    id text PRIMARY KEY,
    credits integer NOT NULL CHECK (credits >= 0),
    reserved integer NOT NULL DEFAULT 0 CHECK (reserved >= 0 AND reserved <= credits)
);
INSERT INTO users (id, credits) VALUES ('demo-a', 100), ('demo-b', 100);
CREATE TABLE jobs (
    id uuid PRIMARY KEY,
    user_id text NOT NULL REFERENCES users(id),
    idem_key text NOT NULL,
    title text NOT NULL,
    simulate_failure boolean NOT NULL DEFAULT false,
    status text NOT NULL DEFAULT 'queued'
        CHECK (status IN ('queued','running','succeeded','failed')),
    attempts integer NOT NULL DEFAULT 0,
    run_token uuid,
    lease_until timestamptz,
    next_dispatch_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (user_id, idem_key)
);
CREATE INDEX jobs_dispatch_idx ON jobs (status, next_dispatch_at);
CREATE INDEX jobs_lease_idx ON jobs (status, lease_until);
CREATE TABLE credit_ledger (
    job_id uuid PRIMARY KEY REFERENCES jobs(id),
    user_id text NOT NULL REFERENCES users(id),
    amount integer NOT NULL CHECK (amount = 1),
    charged_at timestamptz NOT NULL DEFAULT now()
);
