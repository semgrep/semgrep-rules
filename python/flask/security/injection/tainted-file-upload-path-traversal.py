import hashlib
import io
import os
import shutil
import uuid
from pathlib import Path

from flask import Blueprint, Flask, abort, request, send_file, send_from_directory
from flask.views import MethodView
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

app = Flask(__name__)
bp = Blueprint("uploads", __name__)
UPLOAD_DIR = "/var/app/uploads"


@app.route("/upload-cve-pattern", methods=["POST"])
def upload_cve_pattern():
    # Mirrors CVE-2025-6776 (openvpn-cms-flask) upload filename join -> save
    image = request.files.get("image", None)
    path = os.path.join(UPLOAD_DIR, image.filename)
    # ruleid: tainted-file-upload-path-traversal
    image.save(path)
    return "ok"


@app.route("/upload-subscript", methods=["POST"])
def upload_subscript():
    uploaded = request.files["file"]
    dest = os.path.join(UPLOAD_DIR, uploaded.filename)
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-walrus", methods=["POST"])
def upload_walrus():
    if (uploaded := request.files.get("image")):
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(os.path.join(UPLOAD_DIR, uploaded.filename))
    return "ok"


@app.route("/upload-inline", methods=["POST"])
def upload_inline():
    # ruleid: tainted-file-upload-path-traversal
    request.files["file"].save(os.path.join(UPLOAD_DIR, request.files["file"].filename))
    return "ok"


@app.route("/upload-multi", methods=["POST"])
def upload_multi():
    for f in request.files.getlist("files"):
        target = os.path.join(UPLOAD_DIR, f.filename)
        # ruleid: tainted-file-upload-path-traversal
        f.save(target)
    return "ok"


@bp.route("/upload-items", methods=["POST"])
def upload_items():
    for _, f in request.files.items():
        # ruleid: tainted-file-upload-path-traversal
        f.save(os.path.join(UPLOAD_DIR, f.filename))
    return "ok"


@app.route("/upload-values", methods=["POST"])
def upload_values():
    for f in request.files.values():
        # ruleid: tainted-file-upload-path-traversal
        f.save(os.path.join(UPLOAD_DIR, f.filename))
    return "ok"


class UploadView(MethodView):
    def post(self):
        uploaded = request.files["doc"]
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(os.path.join(UPLOAD_DIR, uploaded.filename))
        return "ok"


@app.route("/upload-open", methods=["POST"])
def upload_open():
    uploaded = request.files.get("doc")
    target = os.path.join(UPLOAD_DIR, uploaded.filename)
    # ruleid: tainted-file-upload-path-traversal
    with open(target, "wb") as fh:
        fh.write(uploaded.read())
    return "ok"


@app.route("/upload-send-file", methods=["POST"])
def upload_send_file():
    uploaded = request.files["doc"]
    target = os.path.join(UPLOAD_DIR, uploaded.filename)
    # ruleid: tainted-file-upload-path-traversal
    return send_file(target)


@app.route("/upload-fs-sinks", methods=["POST"])
def upload_fs_sinks():
    uploaded = request.files.get("archive")
    folder = os.path.join(UPLOAD_DIR, uploaded.filename)
    # ruleid: tainted-file-upload-path-traversal
    os.makedirs(folder, exist_ok=True)
    # ruleid: tainted-file-upload-path-traversal
    entries = list(os.walk(folder))
    # ruleid: tainted-file-upload-path-traversal
    os.remove(folder)
    # ruleid: tainted-file-upload-path-traversal
    shutil.move("/tmp/staged.bin", folder)
    return str(len(entries))


@app.route("/upload-pathlib-variants", methods=["POST"])
def upload_pathlib_variants():
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR)
    dest_div = base / uploaded.filename
    # ruleid: tainted-file-upload-path-traversal
    dest_div.write_bytes(uploaded.read())
    dest_join = Path(UPLOAD_DIR).joinpath(uploaded.filename)
    # ruleid: tainted-file-upload-path-traversal
    dest_join.write_text("data")
    dest_resolved_unguarded = (base / uploaded.filename).resolve()
    # ruleid: tainted-file-upload-path-traversal
    dest_resolved_unguarded.write_bytes(uploaded.read())
    return "ok"


def save_helper(uploaded: FileStorage):
    dest = os.path.join(UPLOAD_DIR, uploaded.filename)
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)


@app.route("/upload-keyword-sinks", methods=["POST"])
def upload_keyword_sinks():
    image = request.files.get("image")
    path = os.path.join(UPLOAD_DIR, image.filename)
    # ruleid: tainted-file-upload-path-traversal
    image.save(dst=path)
    # ruleid: tainted-file-upload-path-traversal
    with open(file=path, mode="wb") as fh:
        fh.write(b"x")
    # ruleid: tainted-file-upload-path-traversal
    with io.open(file=path, mode="wb") as fh2:
        fh2.write(b"x")
    # ruleid: tainted-file-upload-path-traversal
    os.makedirs(name=path, exist_ok=True)
    # ruleid: tainted-file-upload-path-traversal
    os.mkdir(path=path)
    # ruleid: tainted-file-upload-path-traversal
    os.remove(path=path)
    # ruleid: tainted-file-upload-path-traversal
    os.unlink(path=path)
    # ruleid: tainted-file-upload-path-traversal
    os.rmdir(path=path)
    # ruleid: tainted-file-upload-path-traversal
    shutil.move(src="/tmp/a", dst=path)
    # ruleid: tainted-file-upload-path-traversal
    shutil.copy(src="/tmp/a", dst=path)
    # ruleid: tainted-file-upload-path-traversal
    return send_file(path_or_file=path)


@app.route("/upload-pathlib-inline", methods=["POST"])
def upload_pathlib_inline():
    f = request.files["doc"]
    # ruleid: tainted-file-upload-path-traversal
    with Path(UPLOAD_DIR, f.filename).open("wb") as fh:
        fh.write(f.read())
    # ruleid: tainted-file-upload-path-traversal
    with (Path(UPLOAD_DIR) / f.filename).open("wb") as fh2:
        fh2.write(f.read())
    # ruleid: tainted-file-upload-path-traversal
    Path(UPLOAD_DIR, f.filename).mkdir(exist_ok=True)
    # ruleid: tainted-file-upload-path-traversal
    Path(UPLOAD_DIR, f.filename).unlink()
    return "ok"


@app.route("/upload-indexed-getlist", methods=["POST"])
def upload_indexed_getlist():
    name = request.files.getlist("a")[0].filename
    # ruleid: tainted-file-upload-path-traversal
    Path(UPLOAD_DIR, name).write_bytes(b"x")
    f = request.files.getlist("a")[0]
    # ruleid: tainted-file-upload-path-traversal
    f.save(os.path.join(UPLOAD_DIR, f.filename))
    return "ok"


@app.route("/upload-shutil-copy-tainted-src", methods=["POST"])
def upload_shutil_copy_tainted_src():
    f = request.files["doc"]
    src = os.path.join(UPLOAD_DIR, f.filename)
    # ruleid: tainted-file-upload-path-traversal
    shutil.copy(src, "/tmp/out1")
    # ruleid: tainted-file-upload-path-traversal
    shutil.copy2(src, "/tmp/out2")
    # ruleid: tainted-file-upload-path-traversal
    shutil.copyfile(src, "/tmp/out3")
    return "ok"


# --- Known incomplete mitigations / bypasses (must still be flagged) ---


@app.route("/upload-bare-realpath-still-unsafe", methods=["POST"])
def upload_bare_realpath_still_unsafe():
    uploaded = request.files["doc"]
    dest = os.path.realpath(os.path.join(UPLOAD_DIR, uploaded.filename))
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-unresolved-is-relative-to-still-unsafe", methods=["POST"])
def upload_unresolved_is_relative_to_still_unsafe():
    # Without .resolve(), Path('/uploads/../../etc/passwd').is_relative_to('/uploads') is True
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR)
    dest = base / uploaded.filename
    if not dest.is_relative_to(base):
        abort(400)
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-non-exiting-guard-still-unsafe", methods=["POST"])
def upload_non_exiting_guard_still_unsafe():
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR).resolve()
    dest = (base / uploaded.filename).resolve()
    if not dest.is_relative_to(base):
        print("outside upload dir")
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-commonprefix-bypass", methods=["POST"])
def upload_commonprefix_bypass():
    # commonprefix('/var/app/uploads', '/var/app/uploads_evil/x') == '/var/app/uploads'
    uploaded = request.files["doc"]
    base = os.path.realpath(UPLOAD_DIR)
    dest = os.path.realpath(os.path.join(base, uploaded.filename))
    if os.path.commonprefix([base, dest]) != base:
        abort(400)
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-startswith-no-sep-bypass", methods=["POST"])
def upload_startswith_no_sep_bypass():
    # '/var/app/uploads_evil/x'.startswith('/var/app/uploads') is True
    uploaded = request.files["doc"]
    base = os.path.realpath(UPLOAD_DIR)
    dest = os.path.realpath(os.path.join(base, uploaded.filename))
    if not dest.startswith(base):
        abort(400)
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-secure-filename-unused", methods=["POST"])
def upload_secure_filename_unused():
    uploaded = request.files["doc"]
    if secure_filename(uploaded.filename):
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(os.path.join(UPLOAD_DIR, uploaded.filename))
    return "ok"


@app.route("/upload-replace-and-normpath-bypass", methods=["POST"])
def upload_replace_and_normpath_bypass():
    uploaded = request.files["doc"]
    cleaned = uploaded.filename.replace("../", "")
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(os.path.join(UPLOAD_DIR, cleaned))
    normed = os.path.normpath(os.path.join(UPLOAD_DIR, uploaded.filename))
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(normed)
    return "ok"


@app.route("/upload-basename-dotdot", methods=["POST"])
def upload_basename_dotdot():
    # os.path.basename('..') returns '..', which resolves to the parent directory
    uploaded = request.files["doc"]
    dest = os.path.join(UPLOAD_DIR, os.path.basename(uploaded.filename))
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-reassigned-after-guard", methods=["POST"])
def upload_reassigned_after_guard():
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR).resolve()
    dest = (base / "safe.txt").resolve()
    if not dest.is_relative_to(base):
        abort(400)
    dest = os.path.join(UPLOAD_DIR, uploaded.filename)
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-branch-and-var-isolation", methods=["POST"])
def upload_branch_and_var_isolation():
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR).resolve()
    dest1 = (base / uploaded.filename).resolve()
    dest2 = os.path.join(UPLOAD_DIR, uploaded.filename)
    if dest1.is_relative_to(base):
        # ok: tainted-file-upload-path-traversal
        uploaded.save(dest1)
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(dest2)
    else:
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(dest1)
    return "ok"


@app.route("/upload-path-name-unsafe", methods=["POST"])
def upload_path_name_unsafe():
    # Path('..').name returns '..', same traversal flaw as os.path.basename('..')
    image = request.files["image"]
    leaf = Path(image.filename).name
    dest = os.path.join(UPLOAD_DIR, leaf)
    # ruleid: tainted-file-upload-path-traversal
    image.save(dest)
    return "ok"


@app.route("/upload-sink-inside-rejected-branch", methods=["POST"])
def upload_sink_inside_rejected_branch():
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR).resolve()
    dest = (base / uploaded.filename).resolve()
    if not dest.is_relative_to(base):
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(dest)
        abort(400)
    return "ok"


@app.route("/upload-sink-inside-rejected-commonpath", methods=["POST"])
def upload_sink_inside_rejected_commonpath():
    uploaded = request.files["doc"]
    base = os.path.realpath(UPLOAD_DIR)
    dest = os.path.realpath(os.path.join(base, uploaded.filename))
    if os.path.commonpath([base, dest]) != base:
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(dest)
        abort(400)
    return "ok"


@app.route("/upload-nested-conditional-exit-bypass", methods=["POST"])
def upload_nested_conditional_exit_bypass():
    uploaded = request.files["doc"]
    strict = False
    base = Path(UPLOAD_DIR).resolve()
    dest = (base / uploaded.filename).resolve()
    if not dest.is_relative_to(base):
        if strict:
            abort(400)
    # ruleid: tainted-file-upload-path-traversal
    uploaded.save(dest)
    return "ok"


@app.route("/upload-reassigned-inside-positive-branch", methods=["POST"])
def upload_reassigned_inside_positive_branch():
    uploaded = request.files["doc"]
    base = os.path.realpath(UPLOAD_DIR)
    dest = os.path.realpath(os.path.join(base, "safe.txt"))
    if os.path.commonpath([base, dest]) == base:
        dest = os.path.join(UPLOAD_DIR, uploaded.filename)
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(dest)
    return "ok"


@app.route("/upload-cross-var-negative-guard-bypass", methods=["POST"])
def upload_cross_var_negative_guard_bypass():
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR).resolve()
    dest1 = (base / uploaded.filename).resolve()
    dest2 = os.path.join(UPLOAD_DIR, uploaded.filename)
    if not dest1.is_relative_to(base):
        abort(400)
    # ruleid: tainted-file-upload-path-traversal
    os.rename(dest1, dest2)
    # ruleid: tainted-file-upload-path-traversal
    shutil.copy(dest1, dest2)
    with open(dest1, "wb") as _:
        # ruleid: tainted-file-upload-path-traversal
        uploaded.save(dest2)
    return "ok"


@app.route("/upload-cross-var-positive-branch-bypass", methods=["POST"])
def upload_cross_var_positive_branch_bypass():
    uploaded = request.files["doc"]
    base = Path(UPLOAD_DIR).resolve()
    dest1 = (base / uploaded.filename).resolve()
    dest2 = os.path.join(UPLOAD_DIR, uploaded.filename)
    if dest1.is_relative_to(base):
        # ruleid: tainted-file-upload-path-traversal
        os.rename(dest1, dest2)
    return "ok"


# --- Safe patterns (must NOT be flagged) ---


@app.route("/upload-safe-secure-filename", methods=["POST"])
def upload_safe_secure_filename():
    image = request.files.get("image")
    safe_name = secure_filename(image.filename)
    dest = os.path.join(UPLOAD_DIR, safe_name)
    # ok: tainted-file-upload-path-traversal
    image.save(dest)
    return "ok"


@app.route("/upload-safe-uuid", methods=["POST"])
def upload_safe_uuid():
    image = request.files["image"]
    dest = os.path.join(UPLOAD_DIR, f"{uuid.uuid4().hex}.bin")
    # ok: tainted-file-upload-path-traversal
    image.save(dest)
    return "ok"


@app.route("/upload-safe-hardcoded-after-logging", methods=["POST"])
def upload_safe_hardcoded_after_logging():
    image = request.files["image"]
    print("Received upload:", image.filename)
    # ok: tainted-file-upload-path-traversal
    image.save("/var/app/uploads/avatar.png")
    return "ok"


@app.route("/upload-safe-hashlib-digest", methods=["POST"])
def upload_safe_hashlib_digest():
    f = request.files["image"]
    digest = hashlib.sha256(f.filename.encode()).hexdigest()
    dest = os.path.join(UPLOAD_DIR, f"{digest}.bin")
    # ok: tainted-file-upload-path-traversal
    f.save(dest)
    return "ok"


@app.route("/upload-safe-is-relative-to", methods=["POST"])
def upload_safe_is_relative_to():
    image = request.files["image"]
    base = Path(UPLOAD_DIR).resolve()
    dest = (base / image.filename).resolve()
    if not dest.is_relative_to(base):
        abort(400)
    # ok: tainted-file-upload-path-traversal
    image.save(dest)
    return "ok"


@app.route("/upload-safe-commonpath-both-orders", methods=["POST"])
def upload_safe_commonpath_both_orders():
    image = request.files["image"]
    base = os.path.realpath(UPLOAD_DIR)
    dest = os.path.realpath(os.path.join(base, image.filename))
    if os.path.commonpath([dest, base]) != base:
        abort(400)
    # ok: tainted-file-upload-path-traversal
    image.save(dest)
    return "ok"


@app.route("/upload-safe-startswith-with-sep", methods=["POST"])
def upload_safe_startswith_with_sep():
    image = request.files["image"]
    base = os.path.realpath(UPLOAD_DIR)
    dest = os.path.realpath(os.path.join(base, image.filename))
    if not dest.startswith(base + os.sep):
        abort(400)
    # ok: tainted-file-upload-path-traversal
    image.save(dest)
    return "ok"


@app.route("/upload-safe-commonpath-positive-branch", methods=["POST"])
def upload_safe_commonpath_positive_branch():
    image = request.files["image"]
    base = os.path.realpath(UPLOAD_DIR)
    dest = os.path.realpath(os.path.join(base, image.filename))
    if os.path.commonpath([base, dest]) == base:
        # ok: tainted-file-upload-path-traversal
        image.save(dest)
    return "ok"


@app.route("/upload-safe-commonpath-nested-in-if", methods=["POST"])
def upload_safe_commonpath_nested_in_if():
    f = request.files.get("image")
    if f and f.filename:
        base = os.path.realpath(UPLOAD_DIR)
        dest = os.path.realpath(os.path.join(base, f.filename))
        if os.path.commonpath([base, dest]) == base:
            # ok: tainted-file-upload-path-traversal
            f.save(dest)
    return "ok"


@app.route("/upload-safe-send-from-directory", methods=["POST"])
def upload_safe_send_from_directory():
    image = request.files["image"]
    # ok: tainted-file-upload-path-traversal
    return send_from_directory(UPLOAD_DIR, image.filename)


@app.route("/upload-safe-send-file-download-name", methods=["POST"])
def upload_safe_send_file_download_name():
    image = request.files["image"]
    safe_path = os.path.join(UPLOAD_DIR, "report.pdf")
    # ok: tainted-file-upload-path-traversal
    return send_file(safe_path, download_name=image.filename)
