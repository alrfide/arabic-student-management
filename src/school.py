#!/usr/bin/env python3
"""نظام إدارة طلاب عربي — Arabic RTL student management system.

Python standard library only (http.server + sqlite3). Students, classes,
attendance, grades with weighted averages and rankings, fee tracking,
and a class report. Works offline, no dependencies.
"""
import html
import json
import os
import sqlite3
import threading
from decimal import Decimal, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

DB_PATH = os.environ.get("SCHOOL_DB", "school.db")
_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS classes(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS students(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, class_id INTEGER REFERENCES classes(id),
  guardian_phone TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS attendance(
  student_id INTEGER, day TEXT, present INTEGER, PRIMARY KEY(student_id, day));
CREATE TABLE IF NOT EXISTS grades(
  id INTEGER PRIMARY KEY, student_id INTEGER, subject TEXT NOT NULL,
  score TEXT NOT NULL, max_score TEXT NOT NULL DEFAULT '100', weight TEXT DEFAULT '1');
CREATE TABLE IF NOT EXISTS fees(
  id INTEGER PRIMARY KEY, student_id INTEGER, amount TEXT NOT NULL,
  paid TEXT NOT NULL DEFAULT '0', note TEXT DEFAULT '');
"""


def dec(v):
    return Decimal(str(v))


def connect(path=DB_PATH):
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


class School:
    def __init__(self, path=DB_PATH):
        self.conn = connect(path)

    def add_class(self, name):
        if not str(name).strip():
            raise ValueError("اسم الصف مطلوب")
        with _lock, self.conn:
            self.conn.execute("INSERT OR IGNORE INTO classes(name) VALUES(?)", (str(name).strip(),))
            return self.conn.execute("SELECT id FROM classes WHERE name=?",
                                     (str(name).strip(),)).fetchone()[0]

    def add_student(self, name, class_name, guardian_phone=""):
        if not str(name).strip():
            raise ValueError("اسم الطالب مطلوب")
        cid = self.add_class(class_name)
        with _lock, self.conn:
            cur = self.conn.execute(
                "INSERT INTO students(name,class_id,guardian_phone) VALUES(?,?,?)",
                (str(name).strip(), cid, guardian_phone))
            return cur.lastrowid

    def students(self, class_name=None):
        q = ("SELECT s.id,s.name,c.name class_name,s.guardian_phone FROM students s "
             "JOIN classes c ON c.id=s.class_id")
        args = []
        if class_name:
            q += " WHERE c.name=?"
            args.append(class_name)
        return [dict(r) for r in self.conn.execute(q + " ORDER BY s.id", args)]

    def _student(self, sid):
        if self.conn.execute("SELECT 1 FROM students WHERE id=?", (sid,)).fetchone() is None:
            raise ValueError("طالب غير موجود")

    def mark_attendance(self, student_id, day, present=True):
        self._student(student_id)
        with _lock, self.conn:
            self.conn.execute("INSERT OR REPLACE INTO attendance VALUES(?,?,?)",
                              (student_id, day, 1 if present else 0))
        return {"student_id": student_id, "day": day, "present": bool(present)}

    def attendance_rate(self, student_id):
        self._student(student_id)
        row = self.conn.execute(
            "SELECT COUNT(*) total, COALESCE(SUM(present),0) present "
            "FROM attendance WHERE student_id=?", (student_id,)).fetchone()
        if not row["total"]:
            return None
        return float((Decimal(row["present"]) * 100 / row["total"]).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP))

    def add_grade(self, student_id, subject, score, max_score=100, weight=1):
        self._student(student_id)
        if dec(max_score) <= 0 or not (0 <= dec(score) <= dec(max_score)):
            raise ValueError("درجة خارج النطاق")
        if dec(weight) <= 0:
            raise ValueError("الوزن يجب أن يكون موجباً")
        with _lock, self.conn:
            cur = self.conn.execute(
                "INSERT INTO grades(student_id,subject,score,max_score,weight) VALUES(?,?,?,?,?)",
                (student_id, subject, str(dec(score)), str(dec(max_score)), str(dec(weight))))
            return cur.lastrowid

    def average(self, student_id):
        """Weighted percentage average across all grades, or None."""
        self._student(student_id)
        rows = self.conn.execute("SELECT * FROM grades WHERE student_id=?", (student_id,)).fetchall()
        if not rows:
            return None
        num = sum(dec(r["score"]) / dec(r["max_score"]) * dec(r["weight"]) for r in rows)
        den = sum(dec(r["weight"]) for r in rows)
        return float((num / den * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    def ranking(self, class_name):
        out = []
        for s in self.students(class_name):
            avg = self.average(s["id"])
            out.append({"id": s["id"], "name": s["name"], "average": avg,
                        "attendance_rate": self.attendance_rate(s["id"])})
        return sorted(out, key=lambda x: (x["average"] is None, -(x["average"] or 0)))

    def add_fee(self, student_id, amount, note=""):
        self._student(student_id)
        if dec(amount) <= 0:
            raise ValueError("المبلغ يجب أن يكون موجباً")
        with _lock, self.conn:
            cur = self.conn.execute("INSERT INTO fees(student_id,amount,note) VALUES(?,?,?)",
                                    (student_id, str(dec(amount)), note))
            return cur.lastrowid

    def pay_fee(self, fee_id, amount):
        with _lock, self.conn:
            row = self.conn.execute("SELECT * FROM fees WHERE id=?", (fee_id,)).fetchone()
            if row is None:
                raise ValueError("رسوم غير موجودة")
            paid = dec(row["paid"]) + dec(amount)
            if dec(amount) <= 0 or paid > dec(row["amount"]):
                raise ValueError("دفعة تتجاوز المستحق")
            self.conn.execute("UPDATE fees SET paid=? WHERE id=?", (str(paid), fee_id))
            return {"fee_id": fee_id, "paid": str(paid),
                    "remaining": str(dec(row["amount"]) - paid)}

    def report(self, class_name):
        ranks = self.ranking(class_name)
        avgs = [r["average"] for r in ranks if r["average"] is not None]
        fees = self.conn.execute(
            "SELECT COALESCE(SUM(CAST(f.amount AS REAL)-CAST(f.paid AS REAL)),0) due "
            "FROM fees f JOIN students s ON s.id=f.student_id "
            "JOIN classes c ON c.id=s.class_id WHERE c.name=?", (class_name,)).fetchone()
        return {"class": class_name, "students": len(ranks),
                "class_average": round(sum(avgs) / len(avgs), 2) if avgs else None,
                "top": ranks[0] if ranks else None,
                "fees_due": str(dec(str(fees["due"])).quantize(Decimal("0.01")))}


def page(school):
    rows = "".join(
        f"<tr><td>{html.escape(s['name'])}</td><td>{html.escape(s['class_name'])}</td></tr>"
        for s in school.students())
    return ("<!doctype html><html lang=ar dir=rtl><meta charset=utf-8><title>إدارة الطلاب</title>"
            "<style>body{font-family:sans-serif;background:#0f172a;color:#e2e8f0}"
            "table{border-collapse:collapse}td{border:1px solid #334155;padding:8px 16px}</style>"
            f"<h1>الطلاب</h1><table>{rows}</table></html>")


def make_handler(school):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body.encode() if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            try:
                if u.path == "/":
                    self._send(200, page(school), "text/html; charset=utf-8")
                elif u.path == "/api/students":
                    self._send(200, school.students(q.get("class", [None])[0]))
                elif u.path == "/api/ranking":
                    self._send(200, school.ranking(q["class"][0]))
                elif u.path == "/api/report":
                    self._send(200, school.report(q["class"][0]))
                else:
                    self._send(404, {"error": "not found"})
            except (ValueError, KeyError) as e:
                self._send(400, {"error": str(e)})

        def do_POST(self):
            try:
                b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                routes = {
                    "/api/students": lambda: {"id": school.add_student(
                        b["name"], b["class"], b.get("guardian_phone", ""))},
                    "/api/attendance": lambda: school.mark_attendance(
                        b["student_id"], b["day"], b.get("present", True)),
                    "/api/grades": lambda: {"id": school.add_grade(
                        b["student_id"], b["subject"], b["score"],
                        b.get("max_score", 100), b.get("weight", 1))},
                    "/api/fees": lambda: {"id": school.add_fee(
                        b["student_id"], b["amount"], b.get("note", ""))},
                    "/api/fees/pay": lambda: school.pay_fee(b["fee_id"], b["amount"]),
                }
                if self.path in routes:
                    self._send(201, routes[self.path]())
                else:
                    self._send(404, {"error": "not found"})
            except (ValueError, KeyError) as e:
                self._send(400, {"error": str(e)})
    return H


def seed(school):
    if not school.students():
        for name in ["أحمد محمد", "سارة علي", "خالد حسن"]:
            sid = school.add_student(name, "الصف الأول أ")
            school.add_grade(sid, "رياضيات", 90)
            school.add_fee(sid, 500, "رسوم الفصل")


if __name__ == "__main__":
    school = School()
    seed(school)
    port = int(os.environ.get("PORT", "8000"))
    print(f"نظام الطلاب يعمل على http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), make_handler(school)).serve_forever()
