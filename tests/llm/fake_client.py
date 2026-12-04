"""An LlmClient that gives prepared answers, so no model has to run."""


class ScriptedClient:
    name, version = "scripted", "1"

    def __init__(self, *answers):
        self.answers = list(answers)
        self.prompts = []

    def complete(self, prompt):
        self.prompts.append(prompt)
        if not self.answers:
            raise AssertionError("the model was asked more often than expected")
        return self.answers.pop(0)
