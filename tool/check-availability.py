#!/usr/bin/env python3
import json,subprocess,sys
r=subprocess.run(['docker','compose','exec','-T','prometheus','wget','-qO-',
 'http://127.0.0.1:9090/api/v1/query?query=probe_success'],capture_output=True,text=True)
try:
    data=json.loads(r.stdout)
    results=data['data']['result']
    expected={
        'nginx':'http://172.28.20.10/',
        'flask':'http://172.28.30.10:5000/health',
        'application':'http://172.28.20.10/health/ready',
        'postgresql':'172.28.30.20:5432',
    }
    current=[
        item for item in results
        if expected.get(item['metric'].get('service'))==item['metric'].get('instance')
    ]
    valid=r.returncode==0 and data['status']=='success' and len(current)==4
    valid=valid and all(item['value'][1]=='1' for item in current)
except (ValueError,KeyError,TypeError): valid=False
print('PASS: 4/4 current application probes' if valid else 'FAIL: expected four successful application probes')
sys.exit(0 if valid else 1)
