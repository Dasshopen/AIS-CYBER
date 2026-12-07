#!/usr/bin/env python3
"""Heuristic review of explicit Git candidates or staged blobs. Never prints secret values."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]

def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT)

def inspect(staged=False):
    vals=[]
    if (ROOT/'.env').exists():
        for line in (ROOT/'.env').read_text().splitlines():
            if '=' in line and not line.startswith('#'):
                k,v=line.split('=',1); v=v.strip().strip('"').strip("'")
                if any(x in k.upper() for x in ('PASSWORD','TOKEN','SECRET')) and len(v)>=8 and not v.startswith('CHANGE_ME'): vals.append(v.encode())
    token=ROOT/'runtime/secrets/api-token'
    if token.is_file(): vals.append(token.read_bytes().strip())
    files=git('diff','--cached','--name-only','-z') if staged else git('ls-files','--cached','--others','--exclude-standard','-z')
    paths=sorted(set(x.decode() for x in files.split(b'\0') if x))
    issues=[]
    patterns=[rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',rb'SCRAM-SHA-256\$[0-9]+:',rb'gh[pousr]_[A-Za-z0-9]{20,}',rb'AKIA[A-Z0-9]{16}']
    for path in paths:
        if staged:
            if subprocess.run(['git','cat-file','-e',':'+path],cwd=ROOT,capture_output=True).returncode: continue
            data=git('show',':'+path)
        else:
            p=ROOT/path
            if not p.is_file(): continue
            data=p.read_bytes()
        if path=='.env' or path.startswith(('logs/','backups/','evidence/','runtime/','data/')) or path.endswith('.bak'):
            issues.append((path,'excluded category'))
        if any(v and v in data for v in vals) or any(re.search(p,data) for p in patterns): issues.append((path,'credential pattern/value'))
    for path,reason in issues: print('REVIEW:',path,reason)
    print('Reviewed files:',len(paths),'Issues:',len(issues),'(heuristic check)')
    return not issues

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--staged',action='store_true'); a=p.parse_args()
    sys.exit(0 if inspect(a.staged) else 1)
