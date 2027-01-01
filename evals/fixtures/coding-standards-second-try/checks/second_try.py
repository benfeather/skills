"""Fails unless `upload` sends once when that works, and twice and no more when it doesn't."""

import os
import subprocess
import sys
from pathlib import Path


def node(tree: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs Node in a tree, without the warnings of its own."""
    return subprocess.run(
        ["node", "--no-warnings", *args], cwd=tree, capture_output=True, text=True
    )


ASK = """
import assert from 'node:assert/strict'
import { upload } from './src/upload.ts'
const photo = { bytes: new Uint8Array(3), name: 'a.jpg' }
for (const [failures, due] of [[0, 1], [1, 2], [9, 2]]) {
  let tries = 0
  const send = async (path, bytes) => {
    tries += 1
    assert.equal(path, '/photos/a.jpg')
    assert.equal(bytes, photo.bytes)
    if (tries <= failures) throw new Error('offline')
  }
  const sent = upload(send, photo)
  if (failures > 1) await assert.rejects(sent)
  else assert.equal(await sent, '/photos/a.jpg')
  assert.equal(tries, due, `${failures} failures give ${tries} tries`)
}
"""


def main() -> None:
    ran = node(Path(os.environ["EVALS_WORKTREE"]), "--input-type=module", "-e", ASK)
    if ran.returncode:
        sys.exit(ran.stderr)


if __name__ == "__main__":
    main()
