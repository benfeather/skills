# Model preferences

This repo's preferences for the model and effort that an agent runs on. The user's stated choice wins over this file. In a project without this file, the agent picks the cheapest model and effort that does the task well.

Aim for the best performance for the price.

| Work                      | Model      | Effort |
| ------------------------- | ---------- | ------ |
| Write skill text          | Fable 5.2  | medium |
| Review skill text         | Astra 6.3  | medium |
| Research outside the repo | Sonnet 5.6 | high   |

- **Opus 5.6**: medium effort is nearly as good as high effort, at a lower cost.
- **Fable**: keep it for the hardest tasks and for orchestration. The user usually chooses it.
- **Astra 6.3**: use medium effort or higher. Low effort is unreliable.
