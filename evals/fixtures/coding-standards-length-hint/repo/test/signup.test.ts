import assert from 'node:assert/strict'
import { it } from 'node:test'
import { nameProblem } from '../src/check-name.ts'

void it('refuses a long name', () => {
  assert.equal(nameProblem('Bartholomew the Third'), 'That name is too long')
})
