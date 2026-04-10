class vacuumcleaner:

    def act(self, state):
        if state == "Dirty":
            return "Clean"
        else:
            return "Do nothing"


agent = vacuumcleaner()

state = "Dirty"

action = agent.act(state)

print("State:", state)
print("Action:", action)