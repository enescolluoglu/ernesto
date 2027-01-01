"""Private atomic review storage for ERNESTO."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from ernesto_review import ReviewSession
from ernesto_persistence import save_session


def private_directory(path):
    path = Path(path)

    if path.is_symlink():
        raise ValueError("Storage symlinks are not accepted")

    path.mkdir(mode=0o700, exist_ok=True)

    if not path.is_dir():
        raise ValueError("Invalid storage directory")

    path.chmod(0o700)
    return path


def prepare_root(root):
    root = Path(root)

    default_root = Path.home() / ".ernesto" / "reviews"

    if root == default_root:
        private_directory(root.parent)
    else:
        root.parent.mkdir(parents=True, exist_ok=True)

    return private_directory(root)


def publish_review(root, report):
    root = prepare_root(root)

    report = json.loads(
        json.dumps(report, ensure_ascii=False)
    )

    session = ReviewSession(report)
    review_id = uuid4()

    with TemporaryDirectory(dir=root) as temporary:
        directory = Path(temporary) / "record"
        directory.mkdir(mode=0o700)

        report_path = directory / "report.json"

        fd = os.open(
            report_path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o600
        )

        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(report, file, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())

        save_session(session, directory / "session.json")

        directory.rename(root / str(review_id))

    return review_id, session
