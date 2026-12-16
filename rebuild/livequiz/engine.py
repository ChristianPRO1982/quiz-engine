import asyncio
import secrets
from dataclasses import dataclass, field
from time import monotonic
from typing import Protocol
from uuid import UUID, uuid4

from .qcm import QUESTIONS, MultipleChoice

SESSION_TTL = 6 * 60 * 60
MAX_SESSIONS = 100
MAX_PLAYERS = 80
CODE_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"


class QuizError(Exception):
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail


class Results(Protocol):
    async def save(self, session_id: UUID, code: str, players: list[dict]) -> None: ...


@dataclass
class Session:
    code: str
    id: UUID = field(default_factory=uuid4)
    host: str = field(default_factory=lambda: secrets.token_urlsafe(32), repr=False)
    players: dict[str, str] = field(default_factory=dict, repr=False)
    game: MultipleChoice = field(default_factory=MultipleChoice)
    phase: str = "lobby"
    step: int = 0
    touched: float = field(default_factory=monotonic)
    listeners: set[asyncio.Event] = field(default_factory=set)
    advance_lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def publish(self) -> None:
        self.touched = monotonic()
        for listener in self.listeners:
            listener.set()

    def authorize(self, role: str, token: str) -> None:
        if role == "host":
            valid = secrets.compare_digest(self.host.encode(), token.encode())
        else:
            valid = token in self.players
        if not valid:
            raise QuizError(403, "Rouvre le lien pour accéder à cette session.")

    def join(self, name: str, token: str) -> str:
        if token in self.players:
            return token
        if self.phase != "lobby":
            raise QuizError(409, "Cette partie a déjà commencé.")
        if len(self.players) >= MAX_PLAYERS:
            raise QuizError(409, "Cette session est complète.")
        token = secrets.token_urlsafe(32)
        self.players[token] = name
        self.publish()
        return token

    def answer(self, token: str, step: int, choice: int) -> None:
        self.authorize("player", token)
        if self.phase != "question" or self.step != step:
            raise QuizError(409, "Cette question est terminée.")
        try:
            changed = self.game.answer(token, choice)
        except ValueError as error:
            raise QuizError(409, str(error)) from error
        if changed:
            self.publish()

    def results(self) -> list[dict]:
        return [
            {"name": name, "score": self.game.score(token)}
            for token, name in self.players.items()
        ]

    async def advance(self, token: str, step: int, storage: Results) -> None:
        self.authorize("host", token)
        async with self.advance_lock:
            if self.step != step or self.phase == "finished":
                raise QuizError(409, "La session a déjà avancé.")
            if self.phase == "lobby":
                self.phase = "question"
            elif self.phase == "question":
                self.game.reveal()
                self.phase = "reveal"
            elif self.game.has_next:
                self.game.next_question()
                self.phase = "question"
            else:
                await storage.save(self.id, self.code, self.results())
                self.phase = "finished"
            self.step += 1
            self.publish()

    def snapshot(self, role: str, token: str) -> dict:
        state = {
            "code": self.code,
            "phase": self.phase,
            "step": self.step,
            "total": len(QUESTIONS),
            "player_count": len(self.players),
        }
        if role == "host":
            state["players"] = list(self.players.values())
            state["answer_count"] = len(self.game.answers)
        else:
            state["name"] = self.players[token]
            state["score"] = self.game.score(token)
            state["selected"] = self.game.answers.get(token)

        if self.phase in {"question", "reveal"}:
            question = self.game.question
            state["number"] = self.game.index + 1
            state["question"] = {"text": question.text, "choices": question.choices}
            if self.phase == "reveal":
                state["correct"] = question.correct
                state["explanation"] = question.explanation
        elif self.phase == "finished" and role == "host":
            state["results"] = self.results()
        return state


class Engine:
    def __init__(self) -> None:
        self.sessions: dict[str, Session] = {}

    def expire(self) -> None:
        cutoff = monotonic() - SESSION_TTL
        for code, session in list(self.sessions.items()):
            if session.touched < cutoff and not session.advance_lock.locked():
                del self.sessions[code]
                for listener in session.listeners:
                    listener.set()

    def create(self) -> Session:
        self.expire()
        if len(self.sessions) >= MAX_SESSIONS:
            raise QuizError(503, "Réessaie dans quelques instants.")
        while True:
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
            if code not in self.sessions:
                session = Session(code)
                self.sessions[code] = session
                return session

    def get(self, code: str) -> Session:
        self.expire()
        session = self.sessions.get(code.upper())
        if session is None:
            raise QuizError(404, "Code introuvable. Vérifie les six caractères.")
        return session
