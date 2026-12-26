"""Where mindtwin keeps its build and downloads when no --home is given. Usage: test_home.py

The end-to-end part runs the real launcher with git, cmake and g++ hidden, so it stops at its first build step
before touching the network. It only means something on a machine without /mnt/comfystorage, and is skipped there.
"""
import importlib.machinery, importlib.util, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRIVE = '/mnt/comfystorage'
bad = 0


def check(n, ok, info=''):
    global bad; bad += not ok; print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f'   {info}'))


l = importlib.machinery.SourceFileLoader('mt', ROOT + '/mindtwin'); mt = importlib.util.module_from_spec(importlib.util.spec_from_loader('mt', l)); l.exec_module(mt)
check('the launcher can say where it will work', hasattr(mt, 'default_home'))
if hasattr(mt, 'default_home'):
    with tempfile.TemporaryDirectory() as t:
        drive, gone = os.path.join(t, 'drive'), os.path.join(t, 'no-such-drive')
        os.mkdir(drive)
        check('MINDTWIN_HOME wins', mt.default_home({'MINDTWIN_HOME': '/x/y'}, drive) == '/x/y')
        check('a machine with the big drive keeps using it', mt.default_home({}, drive) == os.path.join(drive, 'mindtwin'))
        check('elsewhere it uses the data folder', mt.default_home({}, gone) == os.path.expanduser('~/.local/share/mindtwin'), mt.default_home({}, gone))
        check('XDG_DATA_HOME is respected', mt.default_home({'XDG_DATA_HOME': '/d'}, gone) == '/d/mindtwin')

if os.path.exists(DRIVE):
    print(f'SKIP end-to-end: {DRIVE} exists on this machine')
else:
    with tempfile.TemporaryDirectory() as t:
        home, bin_ = os.path.join(t, 'home'), os.path.join(t, 'bin')
        os.makedirs(home); os.makedirs(bin_); os.symlink(sys.executable, os.path.join(bin_, 'python3'))
        env = {'HOME': home, 'PATH': bin_}
        r = subprocess.run([os.path.join(bin_, 'python3'), ROOT + '/mindtwin', '--no-browser'], env=env, capture_output=True, text=True, timeout=60)
        want = os.path.join(home, '.local', 'share', 'mindtwin')
        check('with no --home it starts in the data folder', os.path.isdir(want), (r.returncode, r.stderr.strip()[-200:]))
        check('and stops cleanly at the missing build tools', r.returncode != 0 and 'install these first' in r.stderr, r.stderr.strip()[-200:])
        check(f'and leaves {DRIVE} alone', not os.path.exists(DRIVE))
print('ALL PASS' if not bad else f'{bad} FAILED')
sys.exit(1 if bad else 0)
