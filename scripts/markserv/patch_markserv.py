#!/usr/bin/env python3
"""Add the project's look and feel to an installed markserv.

Appends markserv-extra.css to markserv's markserv.css and markserv-extra.html (a script) to
markdown.html. Safe to run again: it replaces its own block, never stacks a second one. The first run
saves the original files next to them as *.orig. Use --restore to put the originals back.

    python3 scripts/markserv/patch_markserv.py            # find markserv with `npm root -g`
    python3 scripts/markserv/patch_markserv.py --dir <path to markserv/lib/templates>
    python3 scripts/markserv/patch_markserv.py --restore
"""
import argparse, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = 'clay-markserv-custom'
CSS_BLOCK = ('/* >>> {t} (managed by scripts/markserv/patch_markserv.py, do not edit here) */\n{b}\n'
             '/* <<< {t} */\n')
HTML_BLOCK = ('<!-- >>> {t} (managed by scripts/markserv/patch_markserv.py, do not edit here) -->\n{b}\n'
              '<!-- <<< {t} -->\n')


def templates_dir(arg):
    if arg:
        return arg
    try:
        root = subprocess.check_output(['npm', 'root', '-g'], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit('Could not run `npm root -g`. Is Node installed? Or pass --dir.')
    d = os.path.join(root, 'markserv', 'lib', 'templates')
    if not os.path.isdir(d):
        sys.exit(f'markserv is not installed globally ({d} not found). Run: npm install -g markserv@1.21.1')
    return d


def strip_block(text):
    return re.sub(r'(/\* >>> %s.*?<<< %s \*/\n?|<!-- >>> %s.*?<<< %s -->\n?)' % ((TAG,) * 4),
                  '', text, flags=re.S)


def patch(path, block_tpl, extra_file, before=None):
    if not os.path.exists(path + '.orig'):
        shutil.copy2(path, path + '.orig')
    text = strip_block(open(path, encoding='utf-8').read()).rstrip('\n') + '\n'
    block = block_tpl.format(t=TAG, b=open(os.path.join(HERE, extra_file), encoding='utf-8').read().rstrip('\n'))
    if before:  # insert before the last occurrence of `before` (e.g. </body>)
        i = text.rindex(before)
        text = text[:i] + block + text[i:]
    else:
        text += '\n' + block
    open(path, 'w', encoding='utf-8').write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', help='markserv/lib/templates folder (default: from `npm root -g`)')
    ap.add_argument('--restore', action='store_true', help='put the original files back')
    a = ap.parse_args()
    d = templates_dir(a.dir)
    css, html = os.path.join(d, 'markserv.css'), os.path.join(d, 'markdown.html')
    if a.restore:
        for p in (css, html):
            if os.path.exists(p + '.orig'):
                shutil.copy2(p + '.orig', p)
                print('restored', p)
        return
    patch(css, CSS_BLOCK, 'markserv-extra.css')
    patch(html, HTML_BLOCK, 'markserv-extra.html', before='</body>')
    print('patched', css)
    print('patched', html)
    print('Restart markserv and hard-reload the browser tab (Cmd+Shift+R).')


if __name__ == '__main__':
    main()
