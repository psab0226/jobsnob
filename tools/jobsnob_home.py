"""Account-local paths. No personal data or installation-specific path belongs in Git."""
from pathlib import Path
import argparse
import os
import sys

ROOT = Path(__file__).resolve().parent.parent


def config():
    return Path.home()/'.config'/'jobsnob'/'home'


def checked(path):
    home = Path(path).expanduser()
    if not home.is_absolute():
        raise ValueError('Use an absolute path for the JobSnob data directory')
    if any(p.is_symlink() for p in (home, *home.parents)):
        raise ValueError('Choose a real directory without symbolic links')
    home = home.resolve()
    private = home/'Private'
    if (home.is_relative_to(ROOT) or ROOT.is_relative_to(private)
            or any((p/'.git').exists() and ((p/'.git').is_file() or (p/'.git/HEAD').exists())
                   for p in (home, *home.parents)) or (private/'.git').exists()):
        raise ValueError('Keep the profile outside every Git working tree')
    for p in (home, private):
        if p.is_symlink() or (p.exists() and not p.is_dir()):
            raise ValueError('Unsafe profile folder')
        if p.exists() and hasattr(os, 'getuid') and (p.stat().st_uid != os.getuid()
                or p.stat().st_mode & 0o077):
            raise ValueError('Use a folder owned by your account with owner-only permissions')
    return private


def private_dir():
    if 'JOBSNOB_HOME' in os.environ:
        return checked(os.environ['JOBSNOB_HOME'])
    pointer = config()
    if pointer.is_symlink():
        raise ValueError('Unexpected profile link')
    if pointer.exists():
        private = checked(pointer.read_text(encoding='utf8').strip())
        if not private.parent.is_dir():
            raise ValueError('Configured data folder unavailable. Reconnect it before proceeding.')
        return private
    if (ROOT/'Private').exists() or (ROOT/'Private').is_symlink():
        raise ValueError('Older installation found. Follow guide/Storage.md before opening a new tracker.')
    return checked(Path.home()/'.local/share/jobsnob')


def cli_paths():
    # Only rewrite the explicit Private/ prefix in user file arguments.
    for i, value in enumerate(sys.argv[1:],1):
        parts = Path(value).parts
        if parts[:1] == ('Private',):
            dest = private_dir().joinpath(*parts[1:])
            if '..' in parts or not dest.resolve().is_relative_to(private_dir()):
                raise ValueError('Path leaves the profile')
            sys.argv[i] = str(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--link', type=Path, help='Remember the existing data directory for this OS account')
    args = parser.parse_args()
    if args.link:
        if 'JOBSNOB_HOME' in os.environ:
            raise ValueError('Unset JOBSNOB_HOME before linking an account default')
        path = checked(args.link)
        if not path.parent.is_dir():
            raise ValueError('Create the data directory first')
        pointer = config()
        pointer.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not pointer.exists():
            with pointer.open('x',encoding='utf8') as f:
                f.write(str(path.parent)+'\n')
        if private_dir() != path:
            raise ValueError('Account already linked. Inspect the existing profile before switching.')
    path = private_dir()
    print(path)
    print('Tracker found' if (path/'Jobs.sqlite').is_file() else 'No local tracker')
    print('Judgment file found' if (path/'Career/Judgment.md').is_file() else 'No judgment file')


if __name__ == '__main__':
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(str(e))
