import { dotted, euros } from './layout.ts'

export interface Entry {
  text: string
  cents: number
}

/** A line for each entry, then the balance. */
export function statement(entries: Entry[]): string {
  const balance = entries.reduce((sum, entry) => sum + entry.cents, 0)
  const lines = entries.map((entry) => `${dotted(entry.text)} ${euros(entry.cents)}`)
  return [...lines, `${dotted('Balance')} ${euros(balance)}`].join('\n')
}
