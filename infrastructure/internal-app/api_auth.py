"""Small service-token check; this is not employee identity management."""
import hmac
from pathlib import Path
import re


def authorized(header, token_path):
    token=Path(token_path).read_bytes().strip()
    if not re.fullmatch(rb'[0-9a-f]{64}',token):
        raise ValueError('Invalid service token configuration')
    if not isinstance(header,str) or len(header)>256 or not header.startswith('Bearer '):
        return False
    return hmac.compare_digest(header[7:].encode('utf-8'),token)
