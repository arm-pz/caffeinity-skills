"""The bug: a wrong line is rejected, but nobody records that it was tried."""


class Quiz:
    def __init__(self, answer):
        self.answer, self.solved, self.sent_wrong = answer, False, False

    def try_line(self, line):
        if line == self.answer:
            self.solved = True

    def praise(self):
        return "right the first time" if self.solved and not self.sent_wrong else "solved after a retry"
