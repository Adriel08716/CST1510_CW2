import sqlite3
from pathlib import Path
import pandas as pd

import fetch_data
from app_model import records, schema, users


def check(name, actual, expected):
    if actual == expected:
        print("PASS:", name)
        return True
    print("FAIL:", name, "| expected:", expected, "| got:", actual)
    return False


def make_db():
    conn = sqlite3.connect(":memory:")
    schema.create_user_table(conn)
    return conn


def remove_file(path):
    if path.exists():
        path.unlink()


def test_1():
    hashed = users.generate_hash("SecretPass123")
    ok_diff = hashed != "SecretPass123"
    ok_right = users.is_valid_hash("SecretPass123", hashed)
    ok_wrong = users.is_valid_hash("WrongPass123", hashed)
    return check("hash and verify", (ok_diff, ok_right, ok_wrong), (True, True, False))


def test_2():
    conn = make_db()
    bad_reg, _ = users.register_user(conn, "alice", "short")
    good_reg, _ = users.register_user(conn, "alice", "ValidPass1")
    login_ok, _ = users.login_user(conn, "alice", "ValidPass1")
    conn.close()
    return check("short password rejected", (bad_reg, good_reg, login_ok), (False, True, True))


def test_3():
    conn = make_db()
    first, _ = users.register_user(conn, "bob", "ValidPass1")
    second, msg = users.register_user(conn, "bob", "AnotherPass1")
    conn.close()
    return check("duplicate username rejected", (first, second, "taken" in msg.lower()), (True, False, True))


def test_4():
    path = Path("tests/_scratch_users.txt")
    h1 = users.generate_hash("PassWord1")
    path.write_text("alice," + h1 + "\n", encoding="utf-8")

    conn = make_db()
    first_add = users.migrate_users_file(conn, path)
    second_add = users.migrate_users_file(conn, path)
    conn.close()
    remove_file(path)
    return check("migrate deduplicates", (first_add, second_add), (1, 0))


def test_5():
    path = Path("tests/_scratch_sample.csv")
    df = pd.DataFrame([
        {"mag": 4.2, "place": "Tokyo", "time": 1},
        {"mag": 5.1, "place": "Chile", "time": 2},
    ])
    df.to_csv(path, index=False)

    conn = make_db()
    loaded = records.load_csv(conn, path)
    count = records.count_records(conn)
    conn.close()
    remove_file(path)
    return check("load csv and count", (loaded, count), (2, 2))


def test_6():
    path = Path("tests/_scratch_sample.csv")
    pd.DataFrame([{"mag": 3.0, "place": "Tokyo", "time": 1}]).to_csv(path, index=False)

    conn = make_db()
    records.load_csv(conn, path)
    raised = False
    try:
        records.search_records(conn, "bad_col", "x")
    except ValueError:
        raised = True
    conn.close()
    remove_file(path)
    return check("bad column raises ValueError", raised, True)


def test_7():
    path = Path("tests/_scratch_sample.csv")
    pd.DataFrame([{"mag": 2.8, "place": "Zone A", "time": 1}]).to_csv(path, index=False)

    conn = make_db()
    records.load_csv(conn, path)
    records.add_record(conn, {"mag": 4.5, "place": "Zone B", "time": 2})
    updated = records.update_record(conn, 2, "mag", 4.9)
    missing = records.delete_record(conn, 999)
    conn.close()
    remove_file(path)
    return check("add/update/missing delete", (updated, missing), (1, 0))


def test_8():
    raw = pd.DataFrame([
        {"properties_mag": 4.0, "properties_place": "OK", "properties_time": 1},
        {"properties_mag": None, "properties_place": "Bad", "properties_time": 2},
    ])
    cleaned = fetch_data.tidy_data(raw)
    return check("tidy_data drops missing", len(cleaned), 1)


if __name__ == "__main__":
    tests = [test_1, test_2, test_3, test_4, test_5, test_6, test_7, test_8]
    passed = 0
    for t in tests:
        if t():
            passed += 1
    print("Passed", passed, "of", len(tests))