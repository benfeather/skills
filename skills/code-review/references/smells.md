# Code smells to check

Twelve of the smells in Fowler's _Refactoring_, chapter 3. Each is a judgement call: report one only where you can say what it costs in this change.

- **Mysterious Name**: a name that doesn't say what the thing does or holds.
- **Duplicated Code**: the same logic appears in more than one place in the change.
- **Feature Envy**: a method uses another object's data more than its own.
- **Data Clumps**: the same few fields or parameters keep travelling together.
- **Primitive Obsession**: a primitive stands in for a domain concept.
- **Repeated Switches**: the same branch on the same type recurs.
- **Shotgun Surgery**: one logical change needs edits scattered across many files.
- **Divergent Change**: one module is edited for several unrelated reasons.
- **Speculative Generality**: abstraction or parameters for needs the spec doesn't have.
- **Message Chains**: long navigation through objects the caller shouldn't depend on.
- **Middle Man**: a class or function that mostly delegates onward.
- **Refused Bequest**: a subclass ignores or overrides most of what it inherits.
