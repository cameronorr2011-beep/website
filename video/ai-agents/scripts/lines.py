"""Spoken lines for "How AI agents actually work" (Cameron Orr, 9:16 short).

Each line is one narration unit. `key` is used for the WAV name and timing.
"""

LINES = [
    ("l01", "Prompt engineering is dead."),
    ("l02", "Context engineering is next."),
    ("l03", "An agent is not a smarter chatbot."),
    ("l04", "It's a model, with tools, memory, and a loop."),
    ("l05", "You give it a goal, and it works until the job is done."),
    ("l06", "A tool call is how the model touches the real world."),
    ("l07", "It searches, runs code, reads a file, or calls an API."),
    ("l08", "The tool does the work, and sends a real result back."),
    ("l09", "Memory is the agent's shelf."),
    ("l10", "It saves what matters: your preferences, the task, and what worked."),
    ("l11", "But a shelf is not a brain. If it keeps everything, it fills with noise."),
    ("l12", "So a good agent forgets. It ranks, and keeps only what helps."),
    ("l13", "Everything the model sees sits in one place: the context window."),
    ("l14", "Your prompt, the history, the tool results, and the memories."),
    ("l15", "When it fills with junk, the model gets slower, dumber, and forgets the start."),
    ("l16", "That's why context engineering is next."),
    ("l17", "So how does an agent actually work? Plan. Act. Observe. Repeat."),
    ("l18", "It plans a step. It calls a tool. It reads the result."),
    ("l19", "Then it loops, with better information. That loop is the agent."),
    ("l20", "Agents fail in three ways. Context overflows. Memory goes stale. And the loop never stops."),
    ("l21", "The fix is design. Trim what goes in. Save what matters. Check the result before you loop again."),
    ("l22", "The skill is no longer writing prompts. It is designing the loop."),
    ("l23", "Follow for more AI, made simple."),
]

# Title, description, hashtags (also written to video/ai-agents/publish/*)
TITLE = "Prompt Engineering Is Dead. Context Engineering Is Next."
HOOK = "How AI agents actually work: tools, memory and the loop."
