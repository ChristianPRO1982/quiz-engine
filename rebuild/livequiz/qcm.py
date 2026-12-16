from dataclasses import dataclass, field


@dataclass(frozen=True)
class Question:
    text: str
    choices: tuple[str, ...]
    correct: int
    explanation: str


QUESTIONS = (
    Question(
        "Quelle planète du Système solaire possède la journée la plus courte\u00a0?",
        ("Terre", "Mars", "Jupiter", "Saturne"),
        2,
        "Jupiter tourne sur elle-même en un peu moins de 10 heures.",
    ),
    Question(
        "Dans quel pays se trouve la ville de Kyoto\u00a0?",
        ("Corée du Sud", "Japon", "Chine", "Vietnam"),
        1,
        "Kyoto a été la capitale du Japon pendant plus d’un millénaire.",
    ),
    Question(
        "Quel est le plus grand océan de la Terre\u00a0?",
        ("Atlantique", "Indien", "Arctique", "Pacifique"),
        3,
        "Le Pacifique couvre environ un tiers de la surface terrestre.",
    ),
)


@dataclass
class MultipleChoice:
    index: int = 0
    answers: dict[str, int] = field(default_factory=dict)
    scores: dict[str, int] = field(default_factory=dict)

    @property
    def question(self) -> Question:
        return QUESTIONS[self.index]

    @property
    def has_next(self) -> bool:
        return self.index + 1 < len(QUESTIONS)

    def answer(self, player: str, choice: int) -> bool:
        if not 0 <= choice < len(self.question.choices):
            raise ValueError("Choisis une réponse proposée.")
        if player in self.answers:
            if self.answers[player] != choice:
                raise ValueError("Ta réponse est déjà enregistrée.")
            return False
        self.answers[player] = choice
        return True

    def reveal(self) -> None:
        for player, choice in self.answers.items():
            if choice == self.question.correct:
                self.scores[player] = self.scores.get(player, 0) + 1

    def next_question(self) -> None:
        self.index += 1
        self.answers.clear()

    def score(self, player: str) -> int:
        return self.scores.get(player, 0)
