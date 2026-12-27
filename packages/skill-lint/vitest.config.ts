import { defineConfig } from 'vitest/config'

/** How long a test may run: no load reaches it, so it ends only what hangs. */
const testLimitMs = 600_000

export default defineConfig({
  test: {
    environment: 'node',
    include: ['tests/**/*.test.ts'],
    slowTestThreshold: 100,
    testTimeout: testLimitMs,
    hookTimeout: testLimitMs,
    coverage: {
      provider: 'v8',
      include: ['src/**/*.ts'],
      exclude: ['src/cli.ts'],
      reporter: ['text-summary', 'json'],
      reportOnFailure: true,
      reportsDirectory: './.tmp/coverage',
      thresholds: { branches: 100, functions: 100, lines: 100, statements: 100 },
    },
  },
})
