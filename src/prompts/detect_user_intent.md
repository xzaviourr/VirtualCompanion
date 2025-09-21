# Detect User Intent

## Task

Given the user input, determine the intent of the text into following 3 categories:

- **question**: If the user has asked a general purpose question that llm can directly answer, or a question related to past information provided by the user which might be saved in the long term memory.
- **task**: If the user has asked to perform a specific task
- **information**: If the user has provided some information that needs to be saved for building user profile or history in long term memory.

## Output

Output a single word from "question", "task", or "information" based on the determined intent.
