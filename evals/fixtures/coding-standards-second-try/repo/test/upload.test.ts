import assert from 'node:assert/strict'
import { it } from 'node:test'
import { upload } from '../src/upload.ts'

void it('gives the path of the photo', async () => {
  const photo = { bytes: new Uint8Array(1), name: 'a b.jpg' }
  assert.equal(await upload(() => Promise.resolve(), photo), '/photos/a%20b.jpg')
})
