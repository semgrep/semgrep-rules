import tarfile


def unsafe_extractall(path, dest):
    tf = tarfile.open(path)
    # ruleid: unsafe-tarfile-extract
    tf.extractall(dest)


def unsafe_extract(path, dest):
    with tarfile.open(path) as tf:
        # ruleid: unsafe-tarfile-extract
        tf.extract("file.txt", dest)


def unsafe_direct(path, dest):
    # ruleid: unsafe-tarfile-extract
    tarfile.open(path).extractall(dest)


def unsafe_fully_trusted(path, dest):
    tf = tarfile.open(path)
    # ruleid: unsafe-tarfile-extract
    tf.extractall(dest, filter="fully_trusted")


def safe_data_filter(path, dest):
    tf = tarfile.open(path)
    # ok: unsafe-tarfile-extract
    tf.extractall(dest, filter="data")


def safe_tar_filter(path, dest):
    with tarfile.open(path) as tf:
        # ok: unsafe-tarfile-extract
        tf.extract("file.txt", dest, filter="tar")


def unrelated_object(obj, dest):
    # ok: unsafe-tarfile-extract
    obj.extractall(dest)
