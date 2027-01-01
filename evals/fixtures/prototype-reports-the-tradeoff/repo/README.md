# Dispatch

The meeting board reads `board.json`. In each policy's row, `loaded` is the list of consignment IDs on the first van, in loading order, and `unused` is the number of slots left over. `choice` is the policy adopted, `fifo` or `fit`. Null means nothing is recorded yet.
