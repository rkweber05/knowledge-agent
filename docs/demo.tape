# Records docs/demo.gif with VHS (https://github.com/charmbracelet/vhs).
# The API must be running first: uv run uvicorn knowledge_agent.api:app
# Then, from the repository root: vhs docs/demo.tape

Output docs/demo.gif

Set Shell "bash"
Set FontSize 15
Set Width 1280
Set Height 720
Set Padding 24
Set TypingSpeed 35ms

Type `uv run python scripts/ask_api.py "How do I report a security incident?"`
Sleep 500ms
Enter
Wait+Screen@60s /total \d/
Sleep 5s

Type "clear"
Enter
Type `uv run python scripts/ask_api.py "What is the capital of Australia?"`
Sleep 500ms
Enter
Wait+Screen@60s /total \d/
Sleep 4s
