#!/usr/bin/env python3
"""Takes the pictures of the docs again from their recorded steps (docs/tools/shots.log, one line per picture).

  docs/tools/reshoot.sh                        every picture; replaces those that show something else than before
  docs/tools/reshoot.sh browsing- web/io-      only the pictures whose path contains one of the texts
  docs/tools/reshoot.sh --check                replaces nothing, only says which pictures would change
  docs/tools/reshoot.sh --out DIR              where the new pictures and their text go (default: docs/tools/.reshoot)

Every picture gets a home folder of its own with copies of the docs config and data, and a web picture a server of its own, so
that no picture shows what an earlier one left. A line that starts with tui:NAME or web:NAME needs env/variants/NAME (see the
README). The result has one line per picture:

  same      nothing but noise differs (at most --noise blocks of 32x32 pixels: times, counters)
  changed   the picture shows something else; look at DIR/diff/... (old above new) before you commit it
  FAILED    the steps did not run to their end, with the reason
  NO STEPS  no line in shots.log
"""
import argparse, datetime, json, os, re, shlex, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DOCS, ROOT = TOOLS.parent, TOOLS.parent.parent
IMG = DOCS / 'static' / 'img'
BIN = os.environ.get('MANYDB_BIN') or str(ROOT / 'engine' / 'manydb')
PORT, TOKEN = int(os.environ.get('MANYDB_WEB_PORT') or 7797), os.environ.get('MANYDB_WEB_TOKEN') or 'devtoken'


def check(kinds, variants):
    """What is missing on this machine, all of it at once."""
    missing = []
    if not os.access(BIN, os.X_OK):
        missing.append(f'the program {BIN} (`make web build` in the engine repository, or name one in MANYDB_BIN)')
    for tool, why in [('node', 'the browser pictures and the drawing of the terminal ones'), ('ffmpeg', 'the palette of the pictures'), ('go', 'the comparison with the old pictures')] \
            + ([('freeze', 'the terminal pictures: brew install charmbracelet/tap/freeze')] if 'tui' in kinds else []):
        if not shutil.which(tool):
            missing.append(f'{tool} ({why})')
    docker = os.environ.get('DOCKER') or 'docker'
    if any((TOOLS / 'env' / 'variants' / v / 'database.sh').exists() for v in variants) and not shutil.which(docker):
        missing.append(f'{docker} (what some pictures need in the databases; DOCKER names another tool)')
    if not (TOOLS / 'node_modules' / 'playwright').is_dir():
        missing.append('Playwright (`npm install` in docs/tools)')
    elif 'tui' in kinds and shutil.which('node'):
        r = subprocess.run(['node', TOOLS / 'svg2png.mjs'], capture_output=True, text=True)
        if r.returncode:
            missing.append(r.stderr.strip().splitlines()[-1])
    if missing:
        sys.exit('missing:\n  ' + '\n  '.join(missing))


def plan(filters):
    """The recorded line of each picture, {'web/name': (variant, arguments)}, and the pictures without one."""
    lines = {}
    for line in open(TOOLS / 'shots.log'):
        kind, _, args = line.rstrip('\n').partition('\t')
        kind, _, variant = kind.partition(':')
        words = shlex.split(args)
        i = words.index('-o' if kind == 'tui' else '--out')
        lines[f'{kind}/{Path(words[i + 1]).stem}'] = (variant, words[:i] + words[i + 2:])
    chosen = lambda name: not filters or any(f in f'static/img/{name}.png' for f in filters)
    pictures = sorted(f'{p.parent.name}/{p.stem}' for k in ('tui', 'web') for p in (IMG / k).glob('*.png'))
    return {n: v for n, v in lines.items() if chosen(n)}, [p for p in pictures if p not in lines and chosen(p)]


class Home:
    """A home folder with copies of the docs config and data, changed as the variant says."""
    def __init__(self, variant, ago):
        self.dir = Path(tempfile.mkdtemp(prefix='shot-'))
        self.config, self.data = self.dir / '.config', self.dir / '.local' / 'share'
        shutil.copytree(TOOLS / 'env' / 'data', self.data)
        self.env = dict(os.environ, HOME=str(self.dir), MANYDB_DOCS_HOME=str(self.dir), MANYDB_DOCS_CONFIG=str(self.config), MANYDB_DOCS_DATA=str(self.data),
                        MANYDB_BIN=BIN, MANYDB_RESHOOT='1', TZ='UTC')
        extra = TOOLS / 'env' / 'variants' / variant / 'env'
        if variant and extra.exists():  # NAME=VALUE lines for the program alone
            self.env['MANYDB_DOCS_ENV'] = ' '.join(l for l in extra.read_text().splitlines() if l and l[0] != '#')
        subprocess.run([TOOLS / 'shots' / 'config-copy.sh', self.config, variant, self.data], check=True)
        state = self.data / 'manydb' / 'state.json'  # when the demo user used the connections last, in minutes before now
        now = datetime.datetime.now(datetime.timezone.utc)
        state.write_text(json.dumps({'last_connected': {n: (now - datetime.timedelta(minutes=m)).isoformat() for n, m in ago.items()}, **json.loads(state.read_text())}))
        (self.dir / 'reports').symlink_to(TOOLS / 'shots' / 'files')  # the demo user's own files
        self.client = None
        beside = TOOLS / 'env' / 'variants' / variant / 'beside.py'
        if variant and beside.exists():  # a program that runs next to the picture, for example an MCP client
            self.client = subprocess.Popen([sys.executable, beside], cwd=self.dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def close(self):
        if self.client:
            self.client.kill(); self.client.wait()
        shutil.rmtree(self.dir, ignore_errors=True)


def tui(name, variant, args, out):
    home = Home(variant, {'Shop (Postgres)': 20, 'Shop prod replica': 21, 'Shop (MySQL)': 21, 'Shop (MongoDB)': 21, 'Cache (Redis)': 21})
    try:
        r = subprocess.run([TOOLS / 'tui-shot.sh', '-S', '-o', out, *args], cwd=ROOT, env=dict(home.env, HOME=os.environ['HOME']), capture_output=True, text=True, timeout=180)
        out.with_suffix('.txt').write_text(r.stdout)
        if r.returncode:
            return (r.stderr.strip().splitlines() or ['?'])[-1]
        gone = re.search(r'\[manydb exited with (\d+)\]', r.stdout)
        if gone:
            return 'the program ended with ' + gone[1]
    finally:
        home.close()


def web(name, variant, args, out, port):
    home, base = Home(variant, {'Shop (Postgres)': 0, 'Shop prod replica': 0}), f'http://127.0.0.1:{port}'
    log = open(home.dir / 'serve.log', 'w')
    server = subprocess.Popen([TOOLS / 'serve.sh'], cwd=home.dir, env=dict(home.env, MANYDB_WEB_PORT=str(port)), stdin=subprocess.DEVNULL, stdout=log, stderr=log)
    try:
        for _ in range(100):
            if server.poll() is not None:
                return 'the server ended: ' + (home.dir / 'serve.log').read_text().strip()[-300:]
            try:
                urllib.request.urlopen(base + '/', timeout=2).close(); break
            except OSError:
                time.sleep(0.1)
        text = [] if '--text' in args else ['--text']
        r = subprocess.run(['node', TOOLS / 'web-shot.mjs', '--out', out, *args, *text, '--base', base], cwd=ROOT, env=dict(home.env, HOME=os.environ['HOME'], MANYDB_WEB_TOKEN=TOKEN),
                           capture_output=True, text=True, timeout=900)
        out.with_suffix('.txt').write_text(r.stdout + '\n----\n' + r.stderr)
        if r.returncode:
            return next((l for l in r.stderr.splitlines() if l.startswith('failed: ')), r.stderr.strip()[-300:])
    finally:
        server.terminate(); server.wait()
        home.close()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('filter', nargs='*')
    p.add_argument('--check', action='store_true')
    p.add_argument('--out', type=Path, default=TOOLS / '.reshoot')
    p.add_argument('--noise', type=int, default=8, help='blocks that may differ (default 8)')
    p.add_argument('-j', type=int, default=4, metavar='N', help='terminal pictures taken at the same time (default 4); browser ones: half of it')
    o = p.parse_args()
    lines, nosteps = plan(o.filter)
    if not lines and not nosteps:
        sys.exit('no picture matches')
    check({n[:3] for n in lines}, {v for v, _ in lines.values() if v})
    out = o.out.resolve()
    for n in lines:
        out.joinpath(n).parent.mkdir(parents=True, exist_ok=True)
        for suffix in ('.png', '.svg', '.txt', '.failed.png'):
            out.joinpath(n + suffix).unlink(missing_ok=True)
        out.joinpath('diff', n + '.png').unlink(missing_ok=True)

    failed, ports, lock = {}, list(range(PORT, PORT + max(1, o.j // 2))), threading.Lock()

    def one(name):
        variant, args = lines[name]
        try:
            if name.startswith('tui/'):
                why = tui(name, variant, args, out / (name + '.png'))
            else:
                with lock:
                    port = ports.pop()
                try:
                    why = web(name, variant, args, out / (name + '.png'), port)
                finally:
                    with lock:
                        ports.append(port)
        except Exception as e:
            why = repr(e)[-300:]
        if why:
            failed[name] = why
        print('.' if not why else f'\nFAILED {name}: {why}\n', end='', file=sys.stderr, flush=True)

    # what the pictures of a variant need in the databases is made before the first of them and dropped after the last
    variants = sorted({v for v, _ in lines.values()})
    for v in variants:
        names = [n for n in lines if lines[n][0] == v]
        script = TOOLS / 'env' / 'variants' / v / 'database.sh'
        if v and (script.parent / 'beside.py').exists():  # one at a time: they use the same port
            for n in names:
                one(n)
        elif v and script.exists():  # one at a time: its pictures change what they show, or show who else is connected
            if subprocess.run([script, 'up']).returncode:
                failed.update({n: f'{script.relative_to(TOOLS)} up failed' for n in names})
                names = []
            for n in names:
                subprocess.run([script, 'each'])
                one(n)
            subprocess.run([script, 'down'])
        else:
            for kind, n in (('tui/', o.j), ('web/', len(ports))):
                ex = ThreadPoolExecutor(n)
                try:
                    list(ex.map(one, [x for x in names if x.startswith(kind)]))
                except BaseException:  # stopped: do not go through the rest
                    ex.shutdown(wait=False, cancel_futures=True); raise
    print(file=sys.stderr)

    svgs = [a for n in lines if n not in failed and n.startswith('tui/') for a in (out / (n + '.svg'), out / (n + '.png'))]
    if svgs:
        subprocess.run(['node', TOOLS / 'svg2png.mjs', *svgs], check=True)
    done = [n for n in lines if n not in failed]
    if done:
        subprocess.run([TOOLS / 'palette.sh', *[out / (n + '.png') for n in done]], check=True)
        for k in ('tui', 'web'):
            (out / 'diff' / k).mkdir(parents=True, exist_ok=True)
        r = subprocess.run(['go', 'run', './tools/compare', IMG, out, out / 'diff'], cwd=DOCS, input='\n'.join(done), capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr)
    changed = 0
    for line in r.stdout.splitlines() if done else []:
        n, name, *where = line.split('\t')
        small = n.isdigit() and int(n) <= o.noise
        print(f"{'same' if small else 'changed':8} {name}" + (f'  {n} {" ".join(where)}' if n != '0' else ''))
        if not small:
            changed += 1
            if not o.check:
                shutil.copy(out / (name + '.png'), IMG / (name + '.png'))
    for n in failed:
        print(f'FAILED   {n}  {failed[n]}')
    for n in nosteps:
        print(f'NO STEPS {n}')
    print(f'{len(lines) + len(nosteps)} pictures: {len(done) - changed} same, {changed} changed, {len(failed)} failed, {len(nosteps)} without steps')
    sys.exit(1 if failed or nosteps else 0)


signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
main()
