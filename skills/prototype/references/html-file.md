# A shareable HTML file

The user, or someone they send it to who does not read code, opens the file and pushes the model through cases.

- Put everything inline in one file, with no framework, build step, server or network request, so it opens from disk and still works after being sent to someone.
- State the question at the top of the page.
- Label actions and state in the domain's words, not the code's identifiers.
- After every action, show the whole relevant state as labelled fields and mark what the action changed.
- Offer every action at every moment, and show a refused action as refused with its reason. What the model forbids is part of what is being judged.
- Add scripted scenarios for the cases that are hard to reason about on paper: the ordinary path, an awkward edge, and a sequence that should be refused. Each resets to a known starting state and presents its steps as buttons to press in order.
