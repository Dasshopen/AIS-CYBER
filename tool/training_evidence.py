"""Pure evidence checks used by the operator; no Docker or secret access here."""
import re

SEGMENTATION_FLAG='AIS{aegis_zones_enforced_in_practice}'
SOC_FLAG='AIS{aegis_incident_rebuilt_from_traces}'


def segmentation_valid(web,firewall,session,ports):
    start=f'ais_session={session}&phase=start'
    end=f'ais_session={session}&phase=end'
    # Match the actual remote address and successful HTTP status, not a string inside a User-Agent.
    pattern=r'^172\.28\.10\.10 - \S+ \[[^]]+\] "GET /\?([^ ]+) HTTP/1\.[01]" 200 '
    markers=[m.group(1) for line in web.splitlines() if (m:=re.match(pattern,line))]
    if start not in markers or end not in markers or markers.index(start)>=markers.index(end): return False
    targets=[('172.28.30.10',5000),('172.28.30.20',5432),('172.28.40.10',9090)]
    for (dst,dpt),sport in zip(targets,ports,strict=True):
        found=False
        for line in firewall.splitlines():
            if 'AIS_FORWARD_DROP' not in line: continue
            fields=dict(re.findall(r'\b(SRC|DST|PROTO|SPT|DPT)=([^\s]+)',line))
            if fields=={'SRC':'172.28.10.10','DST':dst,'PROTO':'TCP','SPT':str(sport),'DPT':str(dpt)}:
                found=True; break
        if not found: return False
    return True


def soc_valid(answer):
    expected={'source':'172.28.10.10','first_suspicious':'2026-11-18T09:12:00Z',
      'document':'/training/legacy/suppliers/qualification-r3.html',
      'document_status':200,'blocked_destinations':['172.28.30.10:5000','172.28.30.20:5432'],
      'evidence_ids':['W0100','W0106','F0200','F0201'],'outcome':'document_accessed_internal_connections_blocked'}
    if not isinstance(answer,dict): return False
    for k,v in expected.items():
        actual=answer.get(k)
        if isinstance(v,list):
            if not isinstance(actual,list) or sorted(actual)!=sorted(v): return False
        elif actual!=v: return False
    return True
