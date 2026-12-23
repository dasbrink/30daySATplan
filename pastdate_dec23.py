#!/usr/bin/env python3
"""freepracticesat.com, Dec 23 2026
Fixes "Your test is today" for students whose SAT date has already passed.
Run:   python3 pastdate_dec23.py          then click Republish
Undo:  python3 pastdate_dec23.py --undo   then click Republish
"""
import hashlib, os, shutil, sys

BACKUP = '.pastdate_backup_20261223'
CORE, STAGE, INDEX, PLAN = 'plan_core.js', 'plan_stage1.js', 'index.html', 'plan/index.html'
FILES = [CORE, STAGE, INDEX, PLAN]
OLD = {CORE: '516903ed25f1630f1ee34124417febae7841a87c2de2dd24ceaca6398845abfd',
       STAGE: 'cc895228ac31eb34098dcd9b988f0b21eb5c598f41900075484bdeae7fa54685'}
NEW = {CORE: '6ff05699bda8a85171d4bb80108be82d830c1f7a15f30e044751d6aaae0c18ef',
       STAGE: '2d5c1935ee438b2912b906ed00dacf1567dbf023436a2be442d1d84eac71f8f7'}

A1 = """    if (!testDate) {
      return { days: NO_DATE_DAYS, testDate: null, capped: false, noDate: true, tooSoon: false, start: start, endISO: addDays(start, NO_DATE_DAYS - 1) };
"""
B1 = """    // A date that has already gone by counts as no date, so the student sees
    // the plan and is asked for the next date instead of "Your test is today".
    var passed = (testDate && daysBetween(start, testDate) < 0) ? testDate : null;
    if (!testDate || passed) {
      return { days: NO_DATE_DAYS, testDate: null, capped: false, noDate: true, tooSoon: false, passed: passed, start: start, endISO: addDays(start, NO_DATE_DAYS - 1) };
"""
A2 = "    else if (win.noDate) sub = '';\n"
B2 = ("    else if (win.passed) sub = 'Your ' + PC.longDate(win.passed) + ' SAT is behind you. "
      "If you are taking it again, choose your next date here.';\n" + A2)
C_OLD, C_NEW = 'plan_core.js?v=20261015_234949', 'plan_core.js?v=20261223'
S_OLD, S_NEW = 'plan_stage1.js?v=20261019_goal', 'plan_stage1.js?v=20261223'
EDITS = {CORE: [(A1, B1)], STAGE: [(A2, B2)], INDEX: [(C_OLD, C_NEW), (S_OLD, S_NEW)], PLAN: [(C_OLD, C_NEW)]}


def read(p):
    with open(p, 'rb') as f:
        return f.read()


def write(p, b):
    with open(p, 'wb') as f:
        f.write(b)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def stop(reasons):
    print('STOP. Nothing was changed:')
    for r in reasons:
        print('  - ' + r)
    sys.exit(1)


def undo():
    if not all(os.path.exists(os.path.join(BACKUP, f)) for f in FILES):
        stop(['no complete backup found in ' + BACKUP])
    changed = []
    for f in FILES:
        saved = read(os.path.join(BACKUP, f))
        cur = read(f)
        for a, b in EDITS[f]:
            saved = saved.replace(a.encode(), b.encode())
        if cur != saved:
            changed.append(f + ' was changed after this fix, so I will not overwrite it')
    if changed:
        stop(changed)
    for f in FILES:
        shutil.copyfile(os.path.join(BACKUP, f), f)
    shutil.move(BACKUP, BACKUP + '_undone')
    print('UNDONE. The four files are back as they were. Click Republish.')


def install():
    missing = [f + ' not found (run this in the main project folder)' for f in FILES if not os.path.exists(f)]
    if missing:
        stop(missing)
    src = {f: read(f) for f in FILES}
    if (all(sha(src[f]) == NEW[f] for f in NEW) and C_NEW.encode() in src[INDEX]
            and S_NEW.encode() in src[INDEX] and C_NEW.encode() in src[PLAN]):
        print('Already done. Nothing to change.')
        return
    bad = [f + ' is not the version I tested' for f in OLD if sha(src[f]) != OLD[f]]
    for f in FILES:
        for a, b in EDITS[f]:
            n = src[f].count(a.encode())
            if n != 1:
                bad.append('%s: expected one match, found %d' % (f, n))
    if os.path.exists(BACKUP):
        bad.append(BACKUP + ' already exists')
    if bad:
        stop(bad)
    out = {}
    for f in FILES:
        t = src[f]
        for a, b in EDITS[f]:
            t = t.replace(a.encode(), b.encode())
        out[f] = t
    wrong = [f + ' did not come out as tested' for f in NEW if sha(out[f]) != NEW[f]]
    if wrong:
        stop(wrong)
    for f in FILES:
        d = os.path.join(BACKUP, f)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(f, d)
    for f in FILES:
        write(f, out[f])
    if any(read(f) != out[f] for f in FILES):
        for f in FILES:
            shutil.copyfile(os.path.join(BACKUP, f), f)
        stop(['a file did not save correctly, so everything was put back'])
    print('DONE: a past SAT date no longer shows "Your test is today". Click Republish.')


undo() if '--undo' in sys.argv else install()
