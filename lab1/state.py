class Vacuumcleaner:

    def __init__(self):
        self.cleaned = False   # internal state

    def act(self, state):

        if state == "Dirty":
            self.cleaned = True
            return "Clean"

        if state == "Clean" and self.cleaned:
            return "Move"

        return "Wait"

agent = Vacuumcleaner()

print(agent.act("Dirty"))
print(agent.act("Clean"))