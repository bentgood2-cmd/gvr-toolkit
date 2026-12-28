"""The model download, for a machine with no usable copy of gpt-oss. Usage: test_download.py

The first check asks Hugging Face for the first four bytes of the file the launcher would download, through curl as the
launcher does; it is skipped when curl cannot reach the site at all, and fails if the site answers with an error.
The others replace the download with a few bytes written locally, so they need no network.
"""
import collections, hashlib, importlib.machinery, importlib.util, os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0


def check(n, ok, info=''):
    global bad; bad += not ok; print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f'   {info}'))


def load():
    l = importlib.machinery.SourceFileLoader('mt', ROOT + '/mindtwin'); m = importlib.util.module_from_spec(importlib.util.spec_from_loader('mt', l)); l.exec_module(m)
    return m


mt = load()
r = subprocess.run(['curl', '-fsSL', '--max-time', '60', '-r', '0-3', mt.MODEL_URL], capture_output=True)
if r.returncode in (5, 6, 7, 28, 35):
    print(f'SKIP the download address: curl could not reach the site (exit {r.returncode})')
else:
    check('the download address serves a GGUF file', r.returncode == 0 and r.stdout[:4] == b'GGUF', (mt.MODEL_URL, r.returncode, r.stderr.decode()[-200:]))


def fake_download(content):
    """find_model with the network and Ollama replaced: 'curl' writes `content` to the file it was asked to write."""
    m = load()
    def run(*cmd, **kw):
        with open(cmd[cmd.index('-o') + 1], 'wb') as f:
            f.write(content)
    m.run, m.ollama_blob = run, (lambda: None)
    m.shutil = type('S', (), {'which': staticmethod(lambda t: '/usr/bin/' + t),
                             'disk_usage': staticmethod(lambda p: collections.namedtuple('U', 'total used free')(0, 0, 10 ** 12))})
    return m


with tempfile.TemporaryDirectory() as home:
    m = fake_download(b'an error page, not the model')
    try:
        got, why = m.find_model(home), ''
    except SystemExit as e:
        got, why = None, str(e)
    left = sorted(os.listdir(home))
    check('a download that does not match the published checksum is refused', got is None, got)
    check('and nothing is left behind to be used or resumed', left == [], left)
    check('and the message says what happened', 'checksum' in why, why)

with tempfile.TemporaryDirectory() as home:
    content = b'GGUF stand-in for the model'
    m = fake_download(content)
    m.MODEL_SHA256 = hashlib.sha256(content).hexdigest()
    try:
        got = m.find_model(home)
    except SystemExit as e:
        got = 'stopped: ' + str(e)
    check('a download that matches is kept under the usual name', got == os.path.join(home, 'gpt-oss-20b-mxfp4.gguf') and os.path.exists(got), got)

print('ALL PASS' if not bad else f'{bad} FAILED')
sys.exit(1 if bad else 0)
