from app.db import connect
with connect("demo-a") as db:
    rows=db.execute("SELECT id FROM users ORDER BY id").fetchall()
    assert [r["id"] for r in rows]==["demo-a"],rows
    n=db.execute("SELECT count(*) AS n FROM jobs WHERE user_id='demo-b'").fetchone()["n"]
    assert n==0,n
    privileges=db.execute("SELECT current_user AS role, rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname=current_user").fetchone()
    assert not any(privileges[k] for k in ("rolsuper","rolcreatedb","rolcreaterole"))
    assert not db.execute("SELECT has_table_privilege(current_user,'credit_ledger','SELECT') AS allowed").fetchone()["allowed"]
    print("PASS: runtime role:",privileges)
    print("PASS: RLS hides demo-b users and jobs from demo-a")
    print("PASS: API role cannot read credit ledger")
with connect() as db:
    assert db.execute("SELECT count(*) AS n FROM users").fetchone()["n"]==0
    print("PASS: no user context returns zero user rows")
