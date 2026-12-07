#!/usr/bin/env python3
"""Deterministic, wholly fictional case. Never injects into the live logging chain."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import random


def generate(destination):
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    rng=random.Random(42)
    base=dt.datetime(2026,11,18,9,0,tzinfo=dt.timezone.utc)
    rows=[]
    paths=['/','/?section=engineering','/?section=contact','/favicon.ico','/missing-logo.png']
    for i in range(390):
        stamp=base+dt.timedelta(seconds=rng.randrange(1800))
        ip=rng.choice(['172.28.10.21','172.28.10.22','172.28.20.254'])
        path=rng.choice(['/','/health/ready']) if ip=='172.28.20.254' else rng.choice(paths)
        status=404 if path in ['/missing-logo.png','/favicon.ico'] else 200
        rows.append({'timestamp':stamp.isoformat().replace('+00:00','Z'),'event_id':f'B{i:04}',
          'source':ip,'service':'nginx','method':'GET','path':path,'status':status,'bytes':rng.randrange(100,1600)})
    for i,path in enumerate(['/admin','/backup.zip','/robots.txt','/training/legacy/','/training/legacy/suppliers/','/api/employees','/training/legacy/suppliers/qualification-r3.html']):
        stamp=base+dt.timedelta(minutes=12,seconds=i*7)
        status=[404,404,200,200,200,403,200][i]
        rows.append({'timestamp':stamp.isoformat().replace('+00:00','Z'),'event_id':f'W{100+i:04}',
          'source':'172.28.10.10','service':'nginx','method':'GET','path':path,'status':status,'bytes':650 if status==200 else 153})
    for i,(dst,port) in enumerate([('172.28.30.10',5000),('172.28.30.20',5432)]):
        rows.append({'timestamp':f'2026-11-18T09:13:{10+i*10:02}Z','event_id':f'F{200+i:04}',
          'source':'172.28.10.10','service':'firewall','destination':dst,'destination_port':port,
          'source_port':46000+i,'protocol':'TCP','action':'DROP','prefix':'AIS_FORWARD_DROP'})
    rows.append({'timestamp':'2026-11-18T09:04:00Z','event_id':'F0999','source':'172.28.10.23',
      'service':'firewall','destination':'172.28.40.10','destination_port':9090,'source_port':51000,
      'protocol':'TCP','action':'DROP','prefix':'AIS_FORWARD_DROP'})
    rows.sort(key=lambda x:(x['timestamp'],x['event_id']))
    for service in ('nginx','firewall'):
        text=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows if r['service']==service)
        (destination/(service+'.jsonl')).write_text(text)
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(destination.glob('*.jsonl'))}
    (destination/'manifest.json').write_text(json.dumps({'scenario':'AEGIS-IR-0042','timezone':'UTC','events':len(rows),'sha256':manifest},indent=2)+'\n')
    template={'source':'','first_suspicious':'','document':'','document_status':0,'blocked_destinations':[],
      'evidence_ids':[],'outcome':'','conclusion':'State facts, uncertainty, impact, and corrective actions.'}
    (destination/'answer-template.json').write_text(json.dumps(template,indent=2)+'\n')
    return len(rows)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__); a.add_argument('--output',default='runtime/training/case'); args=a.parse_args()
    print('Fictional events generated:',generate(args.output))
