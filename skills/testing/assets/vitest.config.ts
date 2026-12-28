import { defineConfig } from 'vitest/config'

export default defineConfig({
  test: {
    // Ceilings in milliseconds: a test past one fails. testTimeout leaves beforeEach out, so hooks have their own.
    testTimeout: 1000,
    hookTimeout: 1000,
    // The report marks each passing test slower than this
    slowTestThreshold: 100,
    // Several checkouts run tests at once, and the default is every core but one in each
    maxWorkers: 4,
  },
})
