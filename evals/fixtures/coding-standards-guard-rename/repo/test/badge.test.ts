import assert from 'node:assert/strict'
import { it } from 'node:test'
import { badge } from '../src/badge.ts'
import { getMbr } from '../src/members.ts'

const members = [{ id: 7, name: 'Ana' }]

void it('names the member', () => {
  assert.equal(badge(members, 7), 'Ana')
  assert.equal(badge(members, 8), 'Guest')
  assert.equal(getMbr(members, 8), undefined)
})
