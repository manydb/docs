#!/usr/bin/env python3
"""Runs a program in a terminal of its own, sends it keys and prints the screen; tui-shot.sh takes the terminal pictures with it.
It needs nothing but Python 3 (macOS or Linux).

  term.py COLSxROWS BOOT DELAY FILE.ansi 'SHELL COMMAND' [KEY...]

BOOT is the wait in seconds before the first key, DELAY the wait after each key. The screen is printed as text and written to
FILE.ansi with its colours. The folder TERM_HIDE (a throwaway home) is shown as /home/me. Keys: C-d, M-f, S-Tab, Enter, Escape, Tab, Up, Down, Left, Right, Home, End, PageUp, PageDown, BSpace,
DC (delete), Space, F1 to F12; anything else is typed as it is. sleep:N waits N seconds, type:TEXT types TEXT, and
wait:REGEX waits until the screen matches (10 seconds at most, then the run fails).

The screen model understands what Bubble Tea writes (cursor moves, erases, inserts, scroll regions, wide characters, the
alternate screen) and answers the questions a program asks its terminal.
"""
import codecs, fcntl, os, pty, re, select, signal, struct, sys, termios, time, unicodedata

ARROWS = {'Up': 'A', 'Down': 'B', 'Right': 'C', 'Left': 'D', 'Home': 'H', 'End': 'F'}
KEYS = {'Enter': '\r', 'Escape': '\x1b', 'Tab': '\t', 'S-Tab': '\x1b[Z', 'BTab': '\x1b[Z', 'BSpace': '\x7f', 'DC': '\x1b[3~', 'Space': ' ',
        'PageUp': '\x1b[5~', 'PageDown': '\x1b[6~', 'F1': '\x1bOP', 'F2': '\x1bOQ', 'F3': '\x1bOR', 'F4': '\x1bOS',
        **{k: '\x1b[' + v for k, v in ARROWS.items()},
        **{'F%d' % n: '\x1b[%d~' % c for n, c in zip(range(5, 13), (15, 17, 18, 19, 20, 21, 23, 24))}}


def keybytes(k):
    m = re.fullmatch(r'((?:[CMS]-)+)(.+)', k)
    if k in KEYS or not m:
        return KEYS.get(k, k)
    mods, base = m.groups()
    if base in ARROWS:
        return '\x1b[1;%d%s' % (1 + ('S-' in mods) + 2 * ('M-' in mods) + 4 * ('C-' in mods), ARROWS[base])
    s = keybytes(base)
    if 'C-' in mods:
        s = '\x00' if s == ' ' else chr(ord(s.upper()) & 0x1f)
    return '\x1b' + s if 'M-' in mods else s


def width(ch):
    if unicodedata.combining(ch) or ch in '\u200d\ufe0f\ufe0e':
        return 0
    return 2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1


class Screen:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.blank = (' ', None)
        self.main = self._new()
        self.alt = self._new()
        self.buf = self.main
        self.r = self.c = 0
        self.wrap = False
        self.saved = (0, 0)
        self.top, self.bot = 0, rows - 1
        self.style = {}
        self.modes = set()
        self.state = 'ground'
        self.seq = ''
        self.out = b''  # answers to queries, to be written back to the program

    def _new(self):
        return [[self.blank] * self.cols for _ in range(self.rows)]

    def st(self):
        return tuple(sorted(self.style.items())) or None

    def scroll_up(self, n=1):
        for _ in range(n):
            del self.buf[self.top]
            self.buf.insert(self.bot, [self.blank] * self.cols)

    def scroll_down(self, n=1):
        for _ in range(n):
            del self.buf[self.bot]
            self.buf.insert(self.top, [self.blank] * self.cols)

    def linefeed(self):
        if self.r == self.bot:
            self.scroll_up()
        elif self.r < self.rows - 1:
            self.r += 1

    def put(self, ch):
        w = width(ch)
        if w == 0:  # combining mark or joiner: attach to the cell before the cursor
            r, c = self.r, self.c - (0 if self.wrap else 1)
            if self.wrap:
                c = self.c
            while c > 0 and self.buf[r][c][0] == '':
                c -= 1
            if c >= 0:
                self.buf[r][c] = (self.buf[r][c][0] + ch, self.buf[r][c][1])
            return
        if self.wrap or self.c + w > self.cols:
            self.c = 0
            self.linefeed()
            self.wrap = False
        s = self.st()
        self.buf[self.r][self.c] = (ch, s)
        if w == 2 and self.c + 1 < self.cols:
            self.buf[self.r][self.c + 1] = ('', s)
        if self.c + w >= self.cols:
            self.c = self.cols - 1
            self.wrap = True
        else:
            self.c += w

    def feed(self, text):
        for ch in text:
            self.byte(ch)

    def byte(self, ch):
        s = self.state
        if s == 'ground':
            o = ord(ch)
            if ch == '\x1b':
                self.state, self.seq = 'esc', ''
            elif ch == '\r':
                self.c, self.wrap = 0, False
            elif ch in '\n\x0b\x0c':
                self.linefeed(); self.wrap = False
            elif ch == '\b':
                if self.c > 0 and not self.wrap:
                    self.c -= 1
                self.wrap = False
            elif ch == '\t':
                self.c = min(self.cols - 1, (self.c // 8 + 1) * 8); self.wrap = False
            elif o < 0x20 or o == 0x7f:
                pass
            else:
                self.put(ch)
        elif s == 'esc':
            if ch == '[':
                self.state, self.seq = 'csi', ''
            elif ch == ']':
                self.state, self.seq = 'osc', ''
            elif ch in 'P_^X':
                self.state, self.seq = 'str', ''
            elif ch in '()*+#% ':
                self.state = 'skip1'
            else:
                if ch == '7':
                    self.saved = (self.r, self.c)
                elif ch == '8':
                    self.r, self.c = self.saved; self.wrap = False
                elif ch == 'M':
                    if self.r == self.top:
                        self.scroll_down()
                    elif self.r > 0:
                        self.r -= 1
                elif ch == 'D':
                    self.linefeed()
                elif ch == 'E':
                    self.c = 0; self.linefeed()
                elif ch == 'c':
                    self.__init__(self.cols, self.rows)
                self.state = 'ground'
        elif s == 'skip1':
            self.state = 'ground'
        elif s == 'csi':
            if '\x40' <= ch <= '\x7e':
                self.state = 'ground'
                self.csi(self.seq, ch)
            elif ch == '\x1b':
                self.state, self.seq = 'esc', ''
            else:
                self.seq += ch
        elif s == 'osc':
            if ch == '\x07':
                self.osc(self.seq); self.state = 'ground'
            elif ch == '\x1b':
                self.state = 'osc_esc'
            else:
                self.seq += ch
        elif s == 'osc_esc':
            self.osc(self.seq)
            self.state = 'ground'
            if ch != '\\':
                self.state, self.seq = 'esc', ''
                self.byte(ch)
        elif s == 'str':
            if ch == '\x1b':
                self.state = 'str_esc'
        elif s == 'str_esc':
            self.state = 'ground' if ch == '\\' else 'str'

    def osc(self, body):
        num, _, rest = body.partition(';')
        if num in ('10', '11') and rest == '?':
            self.out += ('\x1b]%s;rgb:%s\x1b\\' % (num, 'c0c0/caca/f5f5' if num == '10' else '1a1a/1b1b/2626')).encode()

    def csi(self, seq, fin):
        priv = ''
        while seq and seq[0] in '?<>=':
            priv += seq[0]; seq = seq[1:]
        inter = ''
        while seq and seq[-1] in ' !"#$%&\'':
            inter = seq[-1] + inter; seq = seq[:-1]
        try:
            ps = [int(p) if p else 0 for p in re.split('[;:]', seq)] if seq else []
        except ValueError:
            return
        n = ps[0] if ps and ps[0] else 1
        if priv or inter:
            if priv == '?' and fin in 'hl' and not inter:
                for p in ps:
                    (self.modes.add if fin == 'h' else self.modes.discard)(str(p))
                    if p in (1049, 47, 1047):
                        if fin == 'h':
                            if p == 1049:
                                self.saved = (self.r, self.c)
                            self.alt = self._new(); self.buf = self.alt
                        else:
                            self.buf = self.main
                            if p == 1049:
                                self.r, self.c = self.saved
                        self.wrap = False
            elif priv == '?' and inter == '$' and fin == 'p':  # mode query: say "not recognised"
                self.out += ('\x1b[?%d;0$y' % (ps[0] if ps else 0)).encode()
            elif priv == '>' and fin == 'c':
                self.out += b'\x1b[>0;10;1c'
            return
        self.wrap = False if fin in 'ABCDEFGHfdPL@MXJKST' else self.wrap
        if fin == 'A':
            self.r = max(self.top if self.r >= self.top else 0, self.r - n)
        elif fin in 'Be':
            self.r = min(self.bot if self.r <= self.bot else self.rows - 1, self.r + n)
        elif fin in 'Ca':
            self.c = min(self.cols - 1, self.c + n)
        elif fin == 'D':
            self.c = max(0, self.c - n)
        elif fin == 'E':
            self.r, self.c = min(self.rows - 1, self.r + n), 0
        elif fin == 'F':
            self.r, self.c = max(0, self.r - n), 0
        elif fin == 'Z':
            for _ in range(n):
                self.c = max(0, (self.c - 1) // 8 * 8)
        elif fin == 'I':
            for _ in range(n):
                self.c = min(self.cols - 1, (self.c // 8 + 1) * 8)
        elif fin in 'G`':
            self.c = min(self.cols - 1, n - 1)
        elif fin in 'Hf':
            self.r = min(self.rows - 1, max(0, (ps[0] if ps and ps[0] else 1) - 1))
            self.c = min(self.cols - 1, max(0, (ps[1] if len(ps) > 1 and ps[1] else 1) - 1))
        elif fin == 'd':
            self.r = min(self.rows - 1, n - 1)
        elif fin == 'J':
            m = ps[0] if ps else 0
            row = self.buf[self.r]
            if m == 0:
                row[self.c:] = [self.blank] * (self.cols - self.c)
                for r in range(self.r + 1, self.rows):
                    self.buf[r] = [self.blank] * self.cols
            elif m == 1:
                row[:self.c + 1] = [self.blank] * (self.c + 1)
                for r in range(self.r):
                    self.buf[r] = [self.blank] * self.cols
            else:
                for r in range(self.rows):
                    self.buf[r] = [self.blank] * self.cols
        elif fin == 'K':
            m = ps[0] if ps else 0
            row = self.buf[self.r]
            if m == 0:
                row[self.c:] = [self.blank] * (self.cols - self.c)
            elif m == 1:
                row[:self.c + 1] = [self.blank] * (self.c + 1)
            else:
                self.buf[self.r] = [self.blank] * self.cols
        elif fin == 'X':
            row = self.buf[self.r]
            k = min(n, self.cols - self.c)
            row[self.c:self.c + k] = [(' ', self.st() if any(x[0] in ('bg', 'rev') for x in (self.st() or ())) else None)] * k
        elif fin == 'P':
            row = self.buf[self.r]
            k = min(n, self.cols - self.c)
            del row[self.c:self.c + k]; row.extend([self.blank] * k)
        elif fin == '@':
            row = self.buf[self.r]
            k = min(n, self.cols - self.c)
            row[self.c:self.c] = [self.blank] * k; del row[self.cols:]
        elif fin == 'L':
            if self.top <= self.r <= self.bot:
                for _ in range(min(n, self.bot - self.r + 1)):
                    del self.buf[self.bot]; self.buf.insert(self.r, [self.blank] * self.cols)
        elif fin == 'M':
            if self.top <= self.r <= self.bot:
                for _ in range(min(n, self.bot - self.r + 1)):
                    del self.buf[self.r]; self.buf.insert(self.bot, [self.blank] * self.cols)
        elif fin == 'S':
            self.scroll_up(n)
        elif fin == 'T':
            self.scroll_down(n)
        elif fin == 'b':
            r, c = self.r, self.c - 1
            while c > 0 and self.buf[r][c][0] == '':
                c -= 1
            prev = self.buf[r][c][0] if c >= 0 else ' '
            for _ in range(n):
                self.put(prev or ' ')
        elif fin == 'r':
            self.top = (ps[0] if ps and ps[0] else 1) - 1
            self.bot = (ps[1] if len(ps) > 1 and ps[1] else self.rows) - 1
            if not (0 <= self.top < self.bot < self.rows):
                self.top, self.bot = 0, self.rows - 1
            self.r = self.c = 0
        elif fin == 's':
            self.saved = (self.r, self.c)
        elif fin == 'u':
            if not ps:
                self.r, self.c = self.saved
        elif fin == 'n':
            if ps and ps[0] == 6:
                self.out += ('\x1b[%d;%dR' % (self.r + 1, self.c + 1)).encode()
            elif ps and ps[0] == 5:
                self.out += b'\x1b[0n'
        elif fin == 'c':
            self.out += b'\x1b[?62;22c'
        elif fin == 'm':
            self.sgr(ps or [0])

    def sgr(self, ps):
        i, st = 0, self.style
        names = {1: 'bold', 2: 'dim', 3: 'italic', 4: 'under', 5: 'blink', 7: 'rev', 8: 'hidden', 9: 'strike'}
        off = {22: ('bold', 'dim'), 23: ('italic',), 24: ('under',), 25: ('blink',), 27: ('rev',), 28: ('hidden',), 29: ('strike',)}
        while i < len(ps):
            p = ps[i]
            if p == 0:
                st.clear()
            elif p in names:
                st[names[p]] = 1
            elif p in off:
                for k in off[p]:
                    st.pop(k, None)
            elif p in (38, 48):
                key = 'fg' if p == 38 else 'bg'
                if i + 1 < len(ps) and ps[i + 1] == 2 and i + 4 < len(ps):
                    st[key] = '#%02x%02x%02x' % tuple(ps[i + 2:i + 5]); i += 4
                elif i + 1 < len(ps) and ps[i + 1] == 5 and i + 2 < len(ps):
                    st[key] = 'c%d' % ps[i + 2]; i += 2
            elif 30 <= p <= 37 or 90 <= p <= 97:
                st['fg'] = 'c%d' % (p - 30 if p < 90 else p - 90 + 8)
            elif 40 <= p <= 47 or 100 <= p <= 107:
                st['bg'] = 'c%d' % (p - 40 if p < 100 else p - 100 + 8)
            elif p == 39:
                st.pop('fg', None)
            elif p == 49:
                st.pop('bg', None)
            i += 1

    def hide(self, path):  # shows path as /home/me; what follows it on the row moves up, and blanks fill the gap behind it
        for row in self.buf:
            for p in ('/private' + path, path):
                while (i := ''.join(ch or '\0' for ch, _ in row).find(p)) >= 0:
                    end = next((j for j in range(i, len(row) - 1) if row[j][0] == ' ' and row[j + 1][0] in ' │'), len(row))
                    row[i:end] = [(ch, row[i][1]) for ch in '/home/me'] + row[i + len(p):end] + [(' ', row[end - 1][1])] * (len(p) - len('/home/me'))

    def text(self):
        return '\n'.join(''.join(ch for ch, _ in row).rstrip() for row in self.buf)

    def ansi(self):  # every styled run opens with its whole style and closes with a full reset: freeze ignores SGR 49
        codes = {'bold': '1', 'dim': '2', 'italic': '3', 'under': '4', 'blink': '5', 'rev': '7', 'strike': '9'}

        def colour(v, base):
            return [str(base), '2'] + [str(int(v[i:i + 2], 16)) for i in (1, 3, 5)] if v[0] == '#' else [str(base), '5', v[1:]]
        lines = []
        for row in self.buf:
            line, last = '', None
            for ch, st in row + [('', None)]:
                if st != last:
                    s = dict(st or ())
                    sgr = [codes[k] for k in codes if k in s] + (colour(s['fg'], 38) if 'fg' in s else []) + (colour(s['bg'], 48) if 'bg' in s else [])
                    line += ('\x1b[0m' if last else '') + ('\x1b[' + ';'.join(sgr) + 'm' if sgr else '')
                    last = st
                line += ch
            lines.append(line.rstrip(' '))
        return '\n'.join(lines) + '\n'


def main():
    if len(sys.argv) < 6:
        sys.exit(__doc__)
    size, boot, delay, ansi, cmd, *keys = sys.argv[1:]
    cols, rows = map(int, size.split('x'))
    pid, fd = pty.fork()
    if pid == 0:
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack('HHHH', rows, cols, 0, 0))
        os.execve('/bin/sh', ['sh', '-c', cmd], dict(os.environ, TERM='xterm-256color', COLORTERM='truecolor', LANG='en_US.UTF-8', LC_ALL='en_US.UTF-8'))
    scr, decode, alive = Screen(cols, rows), codecs.getincrementaldecoder('utf-8')('replace').decode, True

    def pump(secs, until=None):  # reads what the program writes for so long, or until the screen matches
        nonlocal alive
        end = time.time() + secs
        while (left := end - time.time()) > 0:
            if until and until.search(scr.text()):
                return True
            if not alive:
                time.sleep(min(left, 0.05)); continue
            if not select.select([fd], [], [], min(left, 0.05))[0]:
                continue
            try:
                data = os.read(fd, 65536)
            except OSError:  # Linux says so when the program has ended
                data = b''
            alive = bool(data)
            scr.feed(decode(data))
            if scr.out:
                send(scr.out)
        return until is None

    def send(data):
        nonlocal alive
        scr.out = b''
        try:
            os.write(fd, data)
        except OSError:
            alive = False

    try:
        pump(float(boot))
        for k in keys:
            if k.startswith('sleep:'):
                pump(float(k[6:]))
            elif k.startswith('wait:'):
                if not pump(10, re.compile(k[5:])):
                    print(scr.text()); sys.exit('the screen never showed ' + k[5:])
            else:
                for part in k[5:] if k.startswith('type:') else [keybytes(k)]:
                    send(part.encode()); pump(0.008)
                pump(float(delay))
        pump(0.4)
    finally:
        for sig in (signal.SIGHUP, signal.SIGKILL):  # the shell is the leader of its own process group: take the program with it
            try:
                os.killpg(pid, sig)
            except OSError:
                break
            time.sleep(0.2)
        os.close(fd); os.waitpid(pid, 0)
    if os.environ.get('TERM_HIDE'):
        scr.hide(os.environ['TERM_HIDE'])
    with open(ansi, 'w') as f:
        f.write(scr.ansi())
    print(scr.text())


main()
