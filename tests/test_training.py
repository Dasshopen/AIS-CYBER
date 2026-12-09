import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock,patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tool'))
from training_evidence import segmentation_valid,soc_valid
import aisctl
import training
spec=importlib.util.spec_from_file_location('soc',ROOT/'tool/generate-soc.py')
soc=importlib.util.module_from_spec(spec); spec.loader.exec_module(soc)


class SegmentationTests(unittest.TestCase):
    def setUp(self):
        self.session='0123456789abcdef'; self.ports=[41001,41002,41003]
        self.web='\n'.join(f'172.28.10.10 - - [18/Nov/2026:09:12:00 +0000] "GET /?ais_session={self.session}&phase={phase} HTTP/1.1" 200 100 "-" "curl"' for phase in ['start','end'])
        self.fw='\n'.join(f'AIS_FORWARD_DROP: IN=x OUT=y SRC=172.28.10.10 DST={dst} PROTO=TCP SPT={sport} DPT={port}' for dst,port,sport in [('172.28.30.10',5000,41001),('172.28.30.20',5432,41002),('172.28.40.10',9090,41003)])
    def test_real_correlated_evidence(self): self.assertTrue(segmentation_valid(self.web,self.fw,self.session,self.ports))
    def test_missing_denial(self): self.assertFalse(segmentation_valid(self.web,self.fw.splitlines()[0],self.session,self.ports))
    def test_wrong_source(self): self.assertFalse(segmentation_valid(self.web,self.fw.replace('SRC=172.28.10.10','SRC=172.28.10.11'),self.session,self.ports))
    def test_wrong_source_port(self): self.assertFalse(segmentation_valid(self.web,self.fw.replace('SPT=41001','SPT=50000'),self.session,self.ports))
    def test_unsuccessful_marker(self): self.assertFalse(segmentation_valid(self.web.replace(' 200 ',' 404 '),self.fw,self.session,self.ports))
    def test_marker_in_user_agent_only(self): self.assertFalse(segmentation_valid('172.28.10.10 - - [date] "GET / HTTP/1.1" 200 1 "-" "'+self.web+'"',self.fw,self.session,self.ports))
    def test_reversed_markers(self): self.assertFalse(segmentation_valid('\n'.join(reversed(self.web.splitlines())),self.fw,self.session,self.ports))
    def test_rotation_inconclusive(self):
        with patch.object(training,'log_position',return_value=[2,900]):
            with self.assertRaises(RuntimeError): training.new_log('unused','unused',[1,100])
    def test_truncation_inconclusive(self):
        with patch.object(training,'log_position',return_value=[1,50]):
            with self.assertRaises(RuntimeError): training.new_log('unused','unused',[1,100])


class ScenarioTests(unittest.TestCase):
    def test_deterministic_case_integrity_and_answer(self):
        with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
            self.assertEqual(soc.generate(a),400); soc.generate(b)
            for p in Path(a).iterdir(): self.assertEqual(p.read_bytes(),(Path(b)/p.name).read_bytes())
            manifest=json.loads((Path(a)/'manifest.json').read_text())
            for name,digest in manifest['sha256'].items(): self.assertEqual(hashlib.sha256((Path(a)/name).read_bytes()).hexdigest(),digest)
            rows=[json.loads(line) for p in Path(a).glob('*.jsonl') for line in p.read_text().splitlines()]
            self.assertEqual(len(rows),400)
            byid={r['event_id']:r for r in rows}
            answer={'source':byid['W0100']['source'],'first_suspicious':byid['W0100']['timestamp'],
              'document':byid['W0106']['path'],'document_status':byid['W0106']['status'],
              'blocked_destinations':[byid[k]['destination']+':'+str(byid[k]['destination_port']) for k in ['F0200','F0201']],
              'evidence_ids':['W0100','W0106','F0200','F0201'],'outcome':'document_accessed_internal_connections_blocked'}
            self.assertTrue(soc_valid(answer)); answer['evidence_ids'][-1]='F0999'; self.assertFalse(soc_valid(answer))
    def test_empty_submission(self): self.assertFalse(soc_valid({}))
    def test_invalid_submission_type(self): self.assertFalse(soc_valid([]))


class PlayerImageTests(unittest.TestCase):
    def test_soc_analysis_tool_is_installed(self):
        dockerfile=(ROOT/'infrastructure/audit-workstation/Dockerfile').read_text()
        self.assertIn('    python3 \\\n',dockerfile)


class InstallerTests(unittest.TestCase):
    def test_existing_env_preserved(self):
        with tempfile.TemporaryDirectory() as d,patch.object(aisctl,'ROOT',Path(d)),patch.object(aisctl,'preflight'):
            p=Path(d)/'.env'; p.write_text('existing-data')
            with self.assertRaises(RuntimeError): aisctl.install(True)
            self.assertEqual(p.read_text(),'existing-data')
    def test_existing_logs_refused_before_env_creation(self):
        with tempfile.TemporaryDirectory() as d,patch.object(aisctl,'ROOT',Path(d)),patch.object(aisctl,'preflight'):
            (Path(d)/'logs').mkdir()
            with self.assertRaises(RuntimeError): aisctl.install(True)
            self.assertFalse((Path(d)/'.env').exists())
    def test_new_secret_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'secrets/api-token'; aisctl.secret_file(p); old=p.read_bytes(); aisctl.secret_file(p)
            self.assertEqual(p.read_bytes(),old); self.assertEqual(p.parent.stat().st_mode & 0o777,0o700)
            self.assertEqual(p.stat().st_mode & 0o777,0o444)
    def test_insecure_existing_secret_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'token'; p.write_text('a'*64); p.chmod(0o600)
            with self.assertRaises(RuntimeError): aisctl.secret_file(p)

    def test_required_local_ports_are_checked(self):
        sock=MagicMock()
        with patch.object(aisctl.socket,'socket',return_value=sock):
            aisctl.check_local_ports()
        binds=sock.__enter__.return_value.bind.call_args_list
        self.assertEqual([item.args[0] for item in binds],[('127.0.0.1',3000),('127.0.0.1',8080)])


    def test_duplicate_env_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'env'; p.write_text('A=1\nA=2\n')
            with self.assertRaises(ValueError): aisctl.read_env(p)
    def test_other_checkout_rejected(self):
        c={'Name':'/ais-database','Config':{'Labels':{'com.docker.compose.project':'ais-lab','com.docker.compose.project.working_dir':'/another/path'}}}
        with patch.object(aisctl,'inventory',return_value=[c]):
            with self.assertRaises(RuntimeError): aisctl.assert_ownership()
