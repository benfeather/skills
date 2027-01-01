/** What is wrong with a name, or undefined when it can be used. */
export function nameProblem(name: string): string | undefined {
  if (name.trim() === '') {
    return 'Enter a name'
  }
  if (name.trim().length > 12) {
    return 'That name is too long'
  }
  return undefined
}
