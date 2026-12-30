import sys

if False:
    # ok: use-sys-exit
    sys.exit(2)

if True:
    # ruleid: use-sys-exit
    exit(3)

    # ruleid: use-sys-exit
    exit()

    # ok: use-sys-exit
    sys.exit()

def check_db(user):
    if user is None:
        # ruleid: use-sys-exit
        exit(4)
    else:
        print(user)
        # ok: use-sys-exit
        sys.exit(0)

if False:
    # ok: use-sys-exit
    from sys import exit

    exit(0)
