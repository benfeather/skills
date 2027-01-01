export interface Member {
  id: number
  name: string
}

/** The member with an id, or undefined when there is none. */
export function getMbr(members: Member[], id: number): Member | undefined {
  return members.find((member) => member.id === id)
}
