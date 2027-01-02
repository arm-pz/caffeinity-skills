"""The fix: the first line tried is written once and never changed by a retry."""


class Quiz:
    def __init__(self, answer):
        self.answer, self.solved, self.first = answer, False, None

    def try_line(self, line):
        if self.first is None:
            self.first = line
        if line == self.answer:
            self.solved = True

    def praise(self):
        return "right the first time" if self.solved and self.first == self.answer else "solved after a retry"
