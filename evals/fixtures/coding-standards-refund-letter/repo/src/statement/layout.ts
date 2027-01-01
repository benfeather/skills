/** An amount of cents as the shop writes it. */
export function euros(cents: number): string {
  const whole = Math.trunc(Math.abs(cents) / 100)
  const grouped = String(whole).replaceAll(/\B(?=(?:\d{3})+$)/gu, '.')
  const rest = String(Math.abs(cents) % 100).padStart(2, '0')
  return `${cents < 0 ? '-' : ''}${grouped},${rest} €`
}

/** Text with dots up to the column where amounts start. */
export function dotted(text: string): string {
  return text.padEnd(30, '.')
}
