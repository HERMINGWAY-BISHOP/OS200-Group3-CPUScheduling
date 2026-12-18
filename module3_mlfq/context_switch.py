class ContextSwitch:
    def __init__(self, cost=1):
        if cost < 0:
            raise ValueError("Context-switch cost cannot be negative.")

        self.cost = cost
        self.switch_count = 0
        self.last_process = None

    def needs_switch(self, next_process):
        return (
            self.last_process is not None
            and self.last_process != next_process
        )

    def begin_switch(self):
        self.switch_count += 1
        return self.cost

    def set_current_process(self, process):
        self.last_process = process

    def perform_switch(self, next_process):
        if self.needs_switch(next_process):
            cost = self.begin_switch()
        else:
            cost = 0

        self.set_current_process(next_process)
        return cost

    def get_switch_count(self):
        return self.switch_count

    def reset(self):
        self.switch_count = 0
        self.last_process = None
