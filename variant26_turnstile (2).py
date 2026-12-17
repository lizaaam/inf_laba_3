import time

CLOSED = "CLOSED"
OPEN = "OPEN"
PASSED = "PASSED"
ERROR = "ERROR"

EVENT_NAMES = {
    "card": "card",
    "карта": "card",
    "push": "push",
    "толчок": "push",
    "толкнуть": "push",
    "pass": "pass",
    "проход": "pass",
    "пройти": "pass"
}

EVENT_LABELS = {
    "card": "карта",
    "push": "толчок",
    "pass": "проход"
}

STATE_LABELS = {
    CLOSED: "Закрыт",
    OPEN: "Открыт",
    PASSED: "Проход выполнен",
    ERROR: "Ошибка"
}


MOORE_TRANSITIONS = {
    CLOSED: {
        "card": OPEN,
        "push": ERROR,
        "pass": CLOSED
    },
    OPEN: {
        "card": OPEN,
        "push": OPEN,
        "pass": PASSED
    },
    PASSED: {
        "card": OPEN,
        "push": ERROR,
        "pass": CLOSED
    },
    ERROR: {
        "card": OPEN,
        "push": ERROR,
        "pass": ERROR
    }
}

MOORE_OUTPUTS = {
    CLOSED: "Турникет закрыт, ожидает карту",
    OPEN: "Турникет открыт, проход разрешён",
    PASSED: "Проход выполнен, турникет закрыт",
    ERROR: "Ошибка, проход заблокирован"
}


MEALY_TRANSITIONS = {
    CLOSED: {
        "card": (OPEN, "Карта принята, турникет открыт"),
        "push": (ERROR, "Несанкционированный толчок: ошибка"),
        "pass": (CLOSED, "Проход запрещён: турникет закрыт")
    },
    OPEN: {
        "card": (OPEN, "Турникет уже открыт"),
        "push": (OPEN, "Турникет остаётся открытым"),
        "pass": (CLOSED, "Проход выполнен, турникет закрыт")
    },
    ERROR: {
        "card": (OPEN, "Ошибка сброшена, карта принята, турникет открыт"),
        "push": (ERROR, "Повторный толчок: ошибка сохраняется"),
        "pass": (ERROR, "Проход запрещён: турникет в состоянии ошибки")
    }
}


class MooreMachine:
    def __init__(self):
        self.state = CLOSED

    def process(self, event):
        if event not in MOORE_TRANSITIONS[self.state]:
            raise ValueError("Неизвестное событие: " + event)
        self.state = MOORE_TRANSITIONS[self.state][event]
        return self.get_output()

    def get_output(self):
        return MOORE_OUTPUTS[self.state]


class MealyMachine:
    def __init__(self):
        self.state = CLOSED

    def process(self, event):
        if event not in MEALY_TRANSITIONS[self.state]:
            raise ValueError("Неизвестное событие: " + event)
        self.state, action = MEALY_TRANSITIONS[self.state][event]
        return action



EVENT_CODES = {
    "card": "c",
    "push": "t",
    "pass": "p"
}

TM_OUTPUTS = {
    "o": "Турникет открыт",
    "r": "Ошибка сброшена, турникет открыт",
    "e": "Зафиксирована ошибка",
    "b": "Проход запрещён",
    "s": "Турникет остаётся открытым",
    "d": "Проход выполнен, турникет закрыт"
}

TM_TRANSITIONS = {
    CLOSED: {
        "c": (OPEN, "o", "R"),
        "t": (ERROR, "e", "R"),
        "p": (CLOSED, "b", "R")
    },
    OPEN: {
        "c": (OPEN, "s", "R"),
        "t": (OPEN, "s", "R"),
        "p": (CLOSED, "d", "R")
    },
    ERROR: {
        "c": (OPEN, "r", "R"),
        "t": (ERROR, "e", "R"),
        "p": (ERROR, "b", "R")
    }
}


class TuringMachine:
    def __init__(self):
        self.state = CLOSED
        self.tape = []
        self.head = 0
        self.steps = 0
        self.halted = False

    def run(self, events):
        self.tape = [EVENT_CODES[event] for event in events] + ["_"]
        self.head = 0
        self.state = CLOSED
        self.steps = 0
        self.halted = False

        while self.tape[self.head] != "_":
            symbol = self.tape[self.head]
            new_state, write_symbol, direction = TM_TRANSITIONS[self.state][symbol]
            self.tape[self.head] = write_symbol
            self.state = new_state
            self.steps += 1

            if direction == "R":
                self.head += 1

        self.halted = True
        return [TM_OUTPUTS[code] for code in self.tape[:len(events)]]


def benchmark(events, repetitions=10000, trials=5):
    moore_times = []
    mealy_times = []

    for _ in range(trials):
        moore = MooreMachine()
        start = time.perf_counter()
        for _ in range(repetitions):
            for event in events:
                moore.process(event)
        moore_times.append(time.perf_counter() - start)

        mealy = MealyMachine()
        start = time.perf_counter()
        for _ in range(repetitions):
            for event in events:
                mealy.process(event)
        mealy_times.append(time.perf_counter() - start)

    return sum(moore_times) / trials, sum(mealy_times) / trials


def main():
    print("Введите события через пробел: карта, толчок, проход")
    print("Можно также использовать: card, push, pass")
    entered_events = input().lower().replace(",", " ").split()

    if not entered_events:
        print("Необходимо ввести хотя бы одно событие.")
        return

    events = []
    for word in entered_events:
        if word not in EVENT_NAMES:
            print("Неизвестное событие:", word)
            print("Допустимые события: карта, толчок, проход")
            return
        events.append(EVENT_NAMES[word])

    moore = MooreMachine()
    print("\nАвтомат Мура:")
    for event in events:
        print(EVENT_LABELS[event], "->", moore.process(event))

    mealy = MealyMachine()
    print("\nАвтомат Мили:")
    for event in events:
        print(EVENT_LABELS[event], "->", mealy.process(event))

    turing = TuringMachine()
    turing_outputs = turing.run(events)
    print("\nМашина Тьюринга:")
    for event, action in zip(events, turing_outputs):
        print(EVENT_LABELS[event], "->", action)
    print("Итоговое состояние турникета:", STATE_LABELS[turing.state], "(" + turing.state + ")")
    print("Количество шагов машины Тьюринга:", turing.steps)
    print("Машина остановлена:", turing.halted)

    moore_time, mealy_time = benchmark(events)
    print("\nСравнение производительности:")
    print("Число повторений последовательности:", 10000)
    print("Длина последовательности:", len(events))
    print("Среднее время автомата Мура:", format(moore_time, ".6f"), "с")
    print("Среднее время автомата Мили:", format(mealy_time, ".6f"), "с")

    if moore_time < mealy_time:
        print("В данном запуске быстрее сработал автомат Мура.")
    elif mealy_time < moore_time:
        print("В данном запуске быстрее сработал автомат Мили.")
    else:
        print("В данном запуске время работы автоматов практически одинаковое.")


if __name__ == "__main__":
    main()
