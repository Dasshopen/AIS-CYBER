#!/usr/bin/env python3
"""AIS operator commands. Docker access is for the operator, never the player."""
import argparse
import ipaddress
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECT = 'ais-lab'
NAMES = ['ais-'+s for s in ('firewall','dmz-web','internal-app','database','audit-workstation','prometheus','grafana','loki','alloy','blackbox')]
SUBNETS = [ipaddress.ip_network(f'172.28.{n}.0/24') for n in (10,20,30,40,50,60)]
ENV_FIXED = {'POSTGRES_DB':'ais_corporate','POSTGRES_USER':'ais_admin','APP_DB_HOST':'172.28.30.20','APP_DB_PORT':'5432','APP_DB_NAME':'ais_corporate','APP_DB_USER':'ais_app'}

def call(args, *, check=True):
    p = subprocess.run(args,cwd=ROOT,capture_output=True,text=True)
    if check and p.returncode:
        raise RuntimeError('Command failed (output suppressed to protect credentials): '+args[0])
    return p

def docker_json(*args):
    return json.loads(call(['docker',*args]).stdout or '[]')

def compose(*args):
    return call(['docker','compose','--project-directory',str(ROOT),'-p',PROJECT,'-f',str(ROOT/'compose.yaml'),*args])

def read_env(path):
    result={}
    for line in path.read_text().splitlines():
        if line.strip() and not line.lstrip().startswith('#'):
            if '=' not in line: raise ValueError('Malformed environment file')
            k,v=line.split('=',1)
            if k in result: raise ValueError('Duplicate environment key')
            result[k]=v
    return result

def validate_env():
    e=read_env(ROOT/'.env')
    for k,v in ENV_FIXED.items():
        if e.get(k)!=v: raise ValueError('Environment identifier disagrees with access policy: '+k)
    for k in ('POSTGRES_PASSWORD','APP_DB_PASSWORD','GRAFANA_ADMIN_PASSWORD'):
        if not e.get(k) or e[k].startswith('CHANGE_ME'): raise ValueError('Missing generated credential: '+k)
    if (ROOT/'.env').stat().st_mode & 0o077: raise ValueError('.env must have mode 0600')

def owned(c):
    labels=c.get('Config',{}).get('Labels') or {}
    return labels.get('com.docker.compose.project')==PROJECT and Path(labels.get('com.docker.compose.project.working_dir','')).resolve()==ROOT

def inventory():
    ids=call(['docker','ps','-aq']).stdout.split()
    return docker_json('inspect',*ids) if ids else []

def assert_ownership():
    for c in inventory():
        if c['Name'].lstrip('/') in NAMES or (c.get('Config',{}).get('Labels') or {}).get('com.docker.compose.project')==PROJECT:
            if not owned(c): raise RuntimeError('AIS name/project belongs to another checkout; refusing')

def check_local_ports():
    for port in (3000,8080):
        with socket.socket() as sock:
            try: sock.bind(('127.0.0.1',port))
            except OSError: raise RuntimeError(f'Port 127.0.0.1:{port} is occupied')

def preflight(fresh=False):
    for exe in ('docker','python3','git','tar','sha256sum','flock'):
        if not shutil.which(exe): raise RuntimeError('Missing prerequisite: '+exe)
    call(['docker','info','--format','{{.ServerVersion}}'])
    call(['docker','compose','version'])
    assert_ownership()
    if fresh:
        if any(owned(c) for c in inventory()): raise RuntimeError('Existing AIS containers: installation refused; use controlled migration')
        for kind in ('network','volume'):
            if call(['docker',kind,'ls','-q','--filter','label=com.docker.compose.project='+PROJECT]).stdout.strip():
                raise RuntimeError('Existing AIS '+kind+' resources: installation refused')
        # Also refuse orphaned standard volume names, even without labels.
        for v in ('postgres-data','prometheus-data','grafana-data','loki-data','alloy-data'):
            if call(['docker','volume','inspect',PROJECT+'_'+v],check=False).returncode==0:
                raise RuntimeError('Existing AIS volume: installation refused')
        ids=call(['docker','network','ls','-q']).stdout.split()
        for net in docker_json('network','inspect',*ids) if ids else []:
            for cfg in net.get('IPAM',{}).get('Config') or []:
                subnet=cfg.get('Subnet')
                if subnet:
                    other=ipaddress.ip_network(subnet,strict=False)
                    if other.version==4 and any(other.overlaps(n) for n in SUBNETS):
                        raise RuntimeError('Docker subnet overlap: '+net['Name'])
        if shutil.which('ip'):
            routes=json.loads(call(['ip','-j','-4','route','show','table','all']).stdout)
            for row in routes:
                dest=row.get('dst','default')
                if dest!='default' and any(ipaddress.ip_network(dest,strict=False).overlaps(n) for n in SUBNETS):
                    raise RuntimeError('Host route overlaps an AIS subnet')
        check_local_ports()
    return True

def secret_file(path):
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    # The parent is operator-only; the bind-mounted file must be readable by the service UID.
    if not path.exists():
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o444)
        with os.fdopen(fd,'w') as f: f.write(secrets.token_hex(32)+'\n')
    if not path.is_file() or path.is_symlink() or len(path.read_text().strip())<32:
        raise RuntimeError('Invalid API token file')
    if path.stat().st_mode & 0o777 != 0o444:
        raise RuntimeError('API token must have mode 0444 inside its operator-only directory')

def install(apply):
    preflight(fresh=True)
    if (ROOT/'.env').exists(): raise RuntimeError('Existing .env preserved; installation refused')
    if not apply: print('Preflight passed. No files or Docker resources changed. Use install --apply on a fresh instance.'); return
    if (ROOT/'logs').exists(): raise RuntimeError('Existing logs preserved; install requires a fresh checkout')
    e=dict(ENV_FIXED)
    e.update({k:secrets.token_hex(32) for k in ('POSTGRES_PASSWORD','APP_DB_PASSWORD','GRAFANA_ADMIN_PASSWORD')})
    fd=os.open(ROOT/'.env',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f: f.write(''.join(f'{k}={v}\n' for k,v in e.items()))
    secret_file(ROOT/'runtime/secrets/api-token')
    # Paths must be new: existing logs are never chmod/chowned by this installer.
    logs=ROOT/'logs'
    if logs.exists(): raise RuntimeError('Existing log directory preserved; inspect before continuing')
    logs.mkdir(mode=0o750)
    for name in ('nginx','flask','postgresql','firewall'): (logs/name).mkdir(mode=0o750)
    compose('config','--quiet')
    compose('build')
    # The helper is ephemeral, offline, scoped to this checkout and new log directories.
    helper='chmod 755 /logs; chown 0:473 /logs/nginx /logs/firewall; chown 1000:473 /logs/flask; chown 70:473 /logs/postgresql; chmod 2750 /logs/nginx /logs/flask /logs/postgresql /logs/firewall'
    call(['docker','run','--rm','--network','none','--security-opt','no-new-privileges:true','--mount',f'type=bind,src={logs},dst=/logs','--entrypoint','sh','ais-database:1.0','-ec',helper])
    # Named volumes require explicit non-root ownership (especially Alloy).
    for name,uid,gid in [('prometheus-data',65534,65534),('grafana-data',472,0),('loki-data',10001,10001),('alloy-data',473,473)]:
        volume=PROJECT+'_'+name
        call(['docker','volume','create','--label','com.docker.compose.project='+PROJECT,
              '--label','com.docker.compose.volume='+name,volume])
        call(['docker','run','--rm','--network','none','--security-opt','no-new-privileges:true','--mount',f'type=volume,src={volume},dst=/data','--entrypoint','sh','ais-database:1.0','-ec',f'chown {uid}:{gid} /data; chmod 750 /data'])
    compose('up','-d','--wait','--wait-timeout','180')
    print('Services started. Run tool/aisctl.py verify; retain .env securely. No credentials printed.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['preflight','install','prepare-upgrade','start','stop','verify','uninstall'])
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--confirm-project',default='')
    a=parser.parse_args()
    if a.command=='preflight': preflight(); print('Prerequisites and ownership checks passed; no deployment validation implied.')
    elif a.command=='install': install(a.apply)
    elif a.command=='prepare-upgrade':
        if not a.apply: print('Would create only runtime/secrets/api-token if absent; .env is preserved.'); return
        preflight(); secret_file(ROOT/'runtime/secrets/api-token'); print('API token prepared; existing .env and Docker resources unchanged.')
    elif a.command=='verify':
        preflight(); validate_env(); compose('config','--quiet')
        p=call(['bash','tests/check-network-hardening.sh'],check=False)
        print(p.stdout); sys.exit(p.returncode)
    else:
        preflight(); validate_env()
        if not a.apply: print('No action. '+a.command+' requires --apply.'); return
        if a.command=='uninstall':
            if a.confirm_project!=PROJECT: raise RuntimeError('Use --confirm-project ais-lab; data volumes will be retained')
            compose('down')
            print('AIS containers/networks removed. Volumes, secrets, logs and backups retained.')
        else: compose('start' if a.command=='start' else 'stop'); print(a.command+' completed; no rebuild/recreation performed.')

if __name__=='__main__':
    try: main()
    except (RuntimeError,ValueError,OSError) as exc: print('FAIL:',exc,file=sys.stderr); sys.exit(1)
