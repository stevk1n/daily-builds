# Dialogue Lint

Catch broken links, unreachable scenes and branches that softlock in a branching game dialogue. A scene with an optional loop is fine if a player can still choose an exit. This is a structural check, not a simulator for conditions, inventory or quests.

Requires Python 3.9 or newer. No dependencies.

From this directory:

```sh
python dialogue_lint.py example.json
python -m unittest -v
```

On Windows, use `py` instead of `python` if needed.

## Input

Save a UTF-8 JSON file. `start` is the opening scene ID. Each entry in `nodes` maps a scene ID to its possible next scenes. An empty list explicitly ends the conversation.

```json
{"start": "intro", "nodes": {"intro": ["goodbye"], "goodbye": []}}
```

Point the command at your own file to check a dialogue. Exit codes: **0** clean, **1** graph issues, **2** unreadable or invalid input.
