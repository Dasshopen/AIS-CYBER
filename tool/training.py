#!/usr/bin/env python3
"""Operator-only training lifecycle and verification. Player shells receive no Docker access."""
import argparse
import importlib.util
import json
from pathlib import Path
import secrets
import subprocess
import sys
import time
from training_evidence import segmentation_valid, soc_valid, SEGMENTATION_FLAG, SOC_FLAG
from aisctl import ROOT, assert_ownership, call

STATE=ROOT/'runtime/training'


def cli(*args,profile=False):
    cmd=['docker','compose','-p','ais-lab','-f','compose.yaml','-f','compose.training.yaml']
    if profile: cmd+=['--profile','database-training']
    return call(cmd+list(args))


def prepare():
    (STATE/'results').mkdir(parents=True,exist_ok=True)
    case=STATE/'case'
    if case.exists() and any(case.iterdir()): raise RuntimeError('Case already exists. Use reset-case --apply to overwrite synthetic case files only.')
    generate=importlib.util.spec_from_file_location('soc',ROOT/'tool/generate-soc.py')
    mod=importlib.util.module_from_spec(generate); generate.loader.exec_module(mod)
    print('Events:',mod.generate(case))


def log_position(container,path):
    out=call(['docker','exec',container,'stat','-c','%i %s',path]).stdout.split()
    return [int(x) for x in out]


def new_log(container,path,before):
    inode,size=log_position(container,path)
    if inode!=before[0] or size<before[1]: raise RuntimeError('Log rotation/truncation: evidence inconclusive; start a new session')
    return call(['docker','exec',container,'tail','-c','+'+str(before[1]+1),path]).stdout


def start03():
    for p in [STATE,STATE/'results']: p.mkdir(parents=True,exist_ok=True)
    if (STATE/'session.json').exists(): raise RuntimeError('Session already open; validate or explicitly reset session')
    state={'id':secrets.token_hex(8),'ports':secrets.SystemRandom().sample(range(41000,60000),3),'created':time.time(),
      'web':log_position('ais-dmz-web','/var/log/ais/access.log'),
      'firewall':log_position('ais-firewall','/var/log/ais/firewall.log')}
    (STATE/'session.json').write_text(json.dumps(state))
    (STATE/'results/03.json').write_text(json.dumps({'session':state['id'],'source_ports':state['ports'],
      'instructions':'Send start and end HTTP markers around your connectivity tests. See exercise 03.'},indent=2)+'\n')
    print('Session armed. Player reads /opt/ais-results/03.json. Max duration: 10 minutes.')


def validate03():
    state=json.loads((STATE/'session.json').read_text())
    if time.time()-state['created']>600: raise RuntimeError('Session expired; reset and retry')
    web=new_log('ais-dmz-web','/var/log/ais/access.log',state['web'])
    fw=new_log('ais-firewall','/var/log/ais/firewall.log',state['firewall'])
    if not segmentation_valid(web,fw,state['id'],state['ports']):
        raise RuntimeError('Evidence incomplete: no flag. Check source, markers, assigned ports and NFLOG collection.')
    (STATE/'results/03.json').write_text(json.dumps({'session':state['id'],'flag':SEGMENTATION_FLAG})+'\n')
    (STATE/'session.json').unlink()
    print('Technical evidence verified. Flag is available in /opt/ais-results/03.json.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['prepare','enable','disable','database-start','database-reset','shell','database-shell','start-03','validate-03','reset-session','validate-05','reset-case'])
    p.add_argument('--apply',action='store_true'); a=p.parse_args()
    assert_ownership()
    mutating={'prepare','enable','disable','database-start','database-reset','reset-session','reset-case'}
    if a.command in mutating and not a.apply: print('No action. '+a.command+' requires --apply.'); return
    if a.command=='prepare': prepare()
    elif a.command=='enable':
        if not (STATE/'case/manifest.json').exists() or not (STATE/'results').is_dir(): raise RuntimeError('Run prepare --apply first')
        cli('up','-d','--no-deps','dmz-web','audit-workstation')
        print('Training enabled; Nginx and audit container may have been recreated. Reference networks unchanged.')
    elif a.command=='disable':
        call(['docker','compose','-p','ais-lab','-f','compose.yaml','up','-d','--no-deps','--force-recreate','dmz-web','audit-workstation'])
        # Remove only the ephemeral extra container; no reference volume is addressed.
        cli('rm','-f','-s','training-db',profile=True)
    elif a.command in {'database-start','database-reset'}:
        args=['up','-d','--build','--no-deps']
        if a.command=='database-reset': args+=['--force-recreate']
        args+=['--wait','--wait-timeout','60']
        cli(*args,'training-db',profile=True)
        print('Ephemeral training database started/reset. Previous exercise data is discarded on recreation.')
    elif a.command in {'shell','database-shell'}:
        service='training-db' if a.command=='database-shell' else 'audit-workstation'
        cmd=['docker','compose','-p','ais-lab','-f','compose.yaml','-f','compose.training.yaml','--profile','database-training','exec','--user','player',service,'/bin/sh']
        sys.exit(subprocess.run(cmd,cwd=ROOT).returncode)
    elif a.command=='start-03': start03()
    elif a.command=='validate-03': validate03()
    elif a.command=='reset-session':
        for f in [STATE/'session.json',STATE/'results/03.json']:
            if f.exists(): f.unlink()
        print('Only session metadata/results removed; live logs retained.')
    elif a.command=='validate-05':
        raw=call(['docker','exec','--user','player','ais-audit-workstation','cat','/home/player/answers.json']).stdout
        if not soc_valid(json.loads(raw)): raise RuntimeError('Investigation evidence does not match; review your timeline')
        (STATE/'results/05.json').write_text(json.dumps({'flag':SOC_FLAG})+'\n')
        print('Investigation facts verified; written conclusion still requires review. Flag: /opt/ais-results/05.json')
    elif a.command=='reset-case':
        spec=importlib.util.spec_from_file_location('soc',ROOT/'tool/generate-soc.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        print('Synthetic case events regenerated:',mod.generate(STATE/'case'))

if __name__=='__main__':
    try: main()
    except (RuntimeError,ValueError,OSError) as exc: print('FAIL:',exc,file=sys.stderr); sys.exit(1)
