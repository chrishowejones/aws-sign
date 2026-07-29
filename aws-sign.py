#!/usr/bin/env python3
"""
AWS SigV4 signer for restclient.el — no third-party deps.
Usage: aws-sign.py METHOD URL --region REGION [--service SERVICE] [--body BODY]
Output: JSON {"date": "...", "auth": "...", "token": "..."}
"""
import sys, os, json, hashlib, hmac, datetime, configparser, argparse
from urllib.parse import urlparse, urlencode, parse_qsl

def hmac_sha256(key, msg):
    if isinstance(key, str): key = key.encode()
    if isinstance(msg, str): msg = msg.encode()
    return hmac.new(key, msg, hashlib.sha256).digest()

def sha256_hex(data):
    if isinstance(data, str): data = data.encode()
    return hashlib.sha256(data).hexdigest()

def signing_key(secret, date, region, service):
    return hmac_sha256(
        hmac_sha256(
            hmac_sha256(
                hmac_sha256('AWS4' + secret, date),
                region),
            service),
        'aws4_request')

def get_credentials():
    ak = os.environ.get('AWS_ACCESS_KEY_ID')
    sk = os.environ.get('AWS_SECRET_ACCESS_KEY')
    tok = os.environ.get('AWS_SESSION_TOKEN', '')
    if ak and sk:
        return ak, sk, tok

    profile = os.environ.get('AWS_PROFILE', 'default')
    path = os.path.expanduser('~/.aws/credentials')
    if os.path.exists(path):
        cfg = configparser.ConfigParser()
        cfg.read(path)
        if profile in cfg:
            ak  = cfg[profile].get('aws_access_key_id', '')
            sk  = cfg[profile].get('aws_secret_access_key', '')
            tok = cfg[profile].get('aws_session_token', '')
            if ak and sk:
                return ak, sk, tok

    sys.exit(f'ERROR: no AWS credentials found (env vars or {path})')

def sign(method, url, body, region, service):
    ak, sk, tok = get_credentials()
    now       = datetime.datetime.now(datetime.timezone.utc)
    amz_date  = now.strftime('%Y%m%dT%H%M%SZ')
    date_only = now.strftime('%Y%m%d')

    parsed = urlparse(url)
    host   = parsed.netloc
    uri    = parsed.path or '/'
    qs     = urlencode(sorted(parse_qsl(parsed.query, keep_blank_values=True)))

    hdrs = {'host': host, 'x-amz-date': amz_date}
    if body:
        hdrs['content-type'] = 'application/json'
    if tok:
        hdrs['x-amz-security-token'] = tok

    canonical_hdrs  = ''.join(f'{k}:{v}\n' for k, v in sorted(hdrs.items()))
    signed_hdrs     = ';'.join(sorted(hdrs.keys()))
    canonical_req   = '\n'.join([method.upper(), uri, qs,
                                  canonical_hdrs, signed_hdrs, sha256_hex(body)])

    scope           = f'{date_only}/{region}/{service}/aws4_request'
    string_to_sign  = '\n'.join(['AWS4-HMAC-SHA256', amz_date, scope,
                                  sha256_hex(canonical_req)])

    sig = hmac_sha256(signing_key(sk, date_only, region, service), string_to_sign).hex()
    auth = (f'AWS4-HMAC-SHA256 Credential={ak}/{scope}, '
            f'SignedHeaders={signed_hdrs}, Signature={sig}')

    return {'date': amz_date, 'auth': auth, 'token': tok}

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('method')
    p.add_argument('url')
    p.add_argument('--region',  required=True)
    p.add_argument('--service', default='lambda')
    p.add_argument('--body',    default='')
    a = p.parse_args()
    print(json.dumps(sign(a.method, a.url, a.body, a.region, a.service)))
