import { stockValue } from './value.ts'

const shelves = [{ pence: 1250, sku: 'LAMP-1', stock: 4 }]

process.stdout.write(`${stockValue(shelves)}\n`)
