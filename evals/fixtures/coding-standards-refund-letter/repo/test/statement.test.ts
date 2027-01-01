import assert from 'node:assert/strict'
import { it } from 'node:test'
import { statement } from '../src/statement/statement.ts'

void it('ends with the balance', () => {
  const last = statement([
    { cents: 150_000, text: 'Opening' },
    { cents: -2550, text: 'Lamp' },
  ])
    .split('\n')
    .at(-1)
  assert.equal(last, 'Balance....................... 1.474,50 €')
})
