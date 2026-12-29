# Web Application Security Assessment: IDOR and SQL Injection

A training assessment of the LH Digital Student Portal, a deliberately vulnerable app. All testing was done on localhost with fictional accounts and records.

## Findings

| ID | Finding | Severity |
|---|---|---|
| F-01 to F-03 | IDOR on student profile, results and API | High |
| F-04 | Unsafe login query (found by code review) | High |
| F-05 | Unsafe search query and raw database errors | Medium |

## What I did

- Confirmed that one student could read another student's records
- Reviewed the source code to find the root causes
- Added a server-side ownership check and parameterized queries
- Retested: unauthorized access was blocked and normal use still worked

## Tools

Kali Linux, Python (Flask), SQLite, browser developer tools

## Files

- [Full report](report.pdf)
- [Vulnerability register](Vulnerability_Register.csv)
- [Fixed code](app_fixed.py) and [patch](my_patch.diff)
- Screenshots are in the appendix of the report

## What I learned

Logging in is not enough: the server must check ownership of every record requested.
