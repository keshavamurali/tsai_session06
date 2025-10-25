from models import MemoryOutput

class Memory:
    def __init__(self):
        self.facts = []

    def add_fact(self, fact: str):
        self.facts.append(fact)

    def get_facts(self):
        return self.facts

    def clear(self):
        self.facts = []

    def recall(self, query: str):

        recall_input = MemoryOutput(input=input_str)
        return MemoryOutput(llm_output)

