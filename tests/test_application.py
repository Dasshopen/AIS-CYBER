import os
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock,patch

try:
    import flask
    import psycopg2
    AVAILABLE=True
except ImportError:
    AVAILABLE=False

@unittest.skipUnless(AVAILABLE,'Flask/psycopg2 unavailable in this interpreter; use isolated in-memory dependency runner')
class ApplicationTests(unittest.TestCase):
    def setUp(self):
        if 'app' not in sys.modules:
            sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'infrastructure/internal-app'))
        import app
        self.module=app; self.client=app.app.test_client()
        self.token='a'*64
        self.conn=MagicMock(); self.cursor=self.conn.cursor.return_value.__enter__.return_value
    def token_mock(self): return patch('api_auth.Path.read_bytes',return_value=(self.token+'\n').encode())
    def test_health_no_database(self):
        with patch.object(self.module,'get_db_connection') as connect:
            self.assertEqual(self.client.get('/health').status_code,200); connect.assert_not_called()
    def test_missing_bearer_denied_before_database(self):
        with self.token_mock(),patch.object(self.module,'get_db_connection') as connect:
            r=self.client.get('/employees'); self.assertEqual(r.status_code,401); connect.assert_not_called()
    def test_incorrect_bearer_denied(self):
        with self.token_mock(): self.assertEqual(self.client.get('/employees',headers={'Authorization':'Bearer '+'b'*64}).status_code,401)
    def test_unicode_bearer_denied(self):
        with self.token_mock(): self.assertEqual(self.client.get('/employees',headers={'Authorization':'Bearer '+chr(233)}).status_code,401)
    def test_missing_secret_fails_closed(self):
        with patch('api_auth.Path.read_bytes',side_effect=FileNotFoundError): self.assertEqual(self.client.get('/employees').status_code,503)
    def test_malformed_secret_fails_closed(self):
        with patch('api_auth.Path.read_bytes',return_value=b'bad'): self.assertEqual(self.client.get('/employees').status_code,503)
    def test_authorized_read(self):
        self.cursor.fetchall.return_value=[{'id':1,'full_name':'Fictional Employee','department':'Engineering','email':'one@aegis.example'}]
        with self.token_mock(),patch.object(self.module,'get_db_connection',return_value=self.conn):
            r=self.client.get('/employees',headers={'Authorization':'Bearer '+self.token})
            self.assertEqual(r.status_code,200); self.assertEqual(len(r.json),1); self.conn.close.assert_called_once()
    def test_ready_discards_employee_data(self):
        self.cursor.fetchone.return_value=(999,)
        with patch.object(self.module,'get_db_connection',return_value=self.conn):
            r=self.client.get('/ready'); self.assertEqual(r.json,{'status':'ready'}); self.assertEqual(r.status_code,200); self.conn.close.assert_called_once()
    def test_ready_permission_failure(self):
        self.cursor.execute.side_effect=psycopg2.errors.InsufficientPrivilege('test-only')
        with patch.object(self.module,'get_db_connection',return_value=self.conn):
            r=self.client.get('/ready'); self.assertEqual(r.status_code,503); self.assertEqual(r.json,{'status':'unavailable'}); self.conn.close.assert_called_once()
    def test_ready_connection_failure(self):
        with patch.object(self.module,'get_db_connection',side_effect=psycopg2.OperationalError('test-only')):
            self.assertEqual(self.client.get('/ready').status_code,503)
