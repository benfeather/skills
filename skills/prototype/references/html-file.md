# A shareable HTML file

- Put everything inline in one file, with no framework, build step, server or network request, so it opens from disk and still works after being sent to someone.
- State the question at the top of the page.
- Label actions and state in the domain's words, not the code's identifiers, since the reader may not read code.
- After every action, show the whole relevant state as labelled fields and mark what the action changed.
- Offer every action at every moment, and show a refused action as refused with its reason. What the model forbids is part of what is being judged.
- Add scripted scenarios for the cases that are hard to reason about on paper: the ordinary path and an awkward edge. Include a refused sequence when the model forbids one. Each resets to a known starting state and presents its steps as buttons to press in order.
