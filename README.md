# __Trip Planner based on PMDA__

Here is the code for the trip planner based on Perception, Memory, Decision and Action. There are 6 files here.

1. __main.py__ : Business logic with entry point and execution flow. Initially it will ask for the travel preferences, such as early morning travel, read-eye ..etc and hotel preferences, such as non-smoking ..etc. That will be stored in the memory.
2. __llm.py__: LLM related calls.
3. __perception.py__: Initial interface which will extract the facts from user input and hand over the facts to Memory.
4. __memory.py__: Memory module which keeps the memory.
5. __decide.py__: Reasoning module which makes the decision and reasoning
6. __act.py__ : Interface to call the Tools using MCP server. 

This is still WIP. Will keep updating this repo.

