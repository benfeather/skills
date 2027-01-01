# Batch loader

The loader reads `handoff.json` at the project root as a single JSON document.

An ordered array of operations. "hold" freezes new starts, "clear" deletes waiting tickets, and "pause-a" or "pause-b" saves that worker’s progress and releases its slot.
