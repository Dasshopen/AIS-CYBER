#!/usr/bin/env python3
import json,subprocess,sys
r=subprocess.run(['docker','compose','exec','-T','prometheus','wget','-qO-',
 'http://127.0.0.1:9090/api/v1/query?query=probe_success'],capture_output=True,text=True)
try:
    data=json.loads(r.stdout)
    results=data['data']['result']
    valid=r.returncode==0 and data['status']=='success' and len(results)==4
    valid=valid and {x['metric']['service'] for x in results}=={'nginx','flask','application','postgresql'}
    valid=valid and all(x['value'][1]=='1' for x in results)
except (ValueError,KeyError,TypeError): valid=False
print('PASS: 4/4 current application probes' if valid else 'FAIL: expected four successful application probes')
sys.exit(0 if valid else 1)
