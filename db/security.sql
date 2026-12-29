\set ON_ERROR_STOP on
\getenv api_pw STUDIO_API_PASSWORD
\getenv worker_pw STUDIO_WORKER_PASSWORD
\getenv monitor_pw STUDIO_MONITOR_PASSWORD
BEGIN;
SELECT 'CREATE ROLE studio_api LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT' WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='studio_api') \gexec
SELECT 'CREATE ROLE studio_worker LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT' WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='studio_worker') \gexec
SELECT 'CREATE ROLE studio_monitor LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT' WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='studio_monitor') \gexec
SELECT format('ALTER ROLE studio_api PASSWORD %L', :'api_pw') \gexec
SELECT format('ALTER ROLE studio_worker PASSWORD %L', :'worker_pw') \gexec
SELECT format('ALTER ROLE studio_monitor PASSWORD %L', :'monitor_pw') \gexec
REVOKE ALL ON DATABASE studio FROM PUBLIC;
GRANT CONNECT ON DATABASE studio TO studio_api,studio_worker,studio_monitor;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO studio_api,studio_worker,studio_monitor;
REVOKE ALL ON users,jobs,credit_ledger FROM PUBLIC,studio_api,studio_worker,studio_monitor;
GRANT SELECT ON users,jobs TO studio_api;
GRANT UPDATE(reserved) ON users TO studio_api;
GRANT INSERT(id,user_id,idem_key,title,simulate_failure) ON jobs TO studio_api;
GRANT SELECT ON users,jobs TO studio_worker;
GRANT UPDATE(credits,reserved) ON users TO studio_worker;
GRANT UPDATE ON jobs TO studio_worker;
GRANT INSERT(job_id,user_id,amount) ON credit_ledger TO studio_worker;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE credit_ledger ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS api_users ON users;
DROP POLICY IF EXISTS api_jobs ON jobs;
DROP POLICY IF EXISTS worker_users ON users;
DROP POLICY IF EXISTS worker_jobs ON jobs;
DROP POLICY IF EXISTS worker_ledger ON credit_ledger;
CREATE POLICY api_users ON users TO studio_api USING (id = current_setting('app.user_id',true)) WITH CHECK (id = current_setting('app.user_id',true));
CREATE POLICY api_jobs ON jobs TO studio_api USING (user_id = current_setting('app.user_id',true)) WITH CHECK (user_id = current_setting('app.user_id',true));
CREATE POLICY worker_users ON users TO studio_worker USING (true) WITH CHECK (true);
CREATE POLICY worker_jobs ON jobs TO studio_worker USING (true) WITH CHECK (true);
CREATE POLICY worker_ledger ON credit_ledger TO studio_worker WITH CHECK (true);
CREATE OR REPLACE VIEW job_status_counts AS SELECT status,count(*) AS n FROM jobs GROUP BY status;
REVOKE ALL ON job_status_counts FROM PUBLIC;
GRANT SELECT ON job_status_counts TO studio_monitor;
COMMIT;
