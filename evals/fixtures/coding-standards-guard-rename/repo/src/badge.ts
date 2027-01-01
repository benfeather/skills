import { getMbr } from './members.ts'
import type { Member } from './members.ts'

/** What a member's badge says. */
export function badge(members: Member[], id: number): string {
  return getMbr(members, id)?.name ?? 'Guest'
}
