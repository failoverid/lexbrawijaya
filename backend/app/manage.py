"""Kelola akun:  python -m app.manage add-user <nama>"""

import getpass
import sys

from . import store

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "add-user":
        sys.exit(__doc__)
    pw = getpass.getpass("Kata sandi (min. 10 karakter): ")
    if pw != getpass.getpass("Ulangi: "):
        sys.exit("Kata sandi tidak sama.")
    try:
        store.add_user(sys.argv[2], pw)
    except ValueError as e:
        sys.exit(str(e))
    print("Akun tersimpan.")
