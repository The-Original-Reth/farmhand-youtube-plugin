"""
The YouTube side of the stream: the title, description and the video's own YouTube settings set on the broadcast
while live (Farmhand's own broadcast, signed in; with a pasted key, the title and description on the one YouTube
made), and how setting the title went, for the page. Part of runner.Stream.
"""
from __future__ import annotations

from ..store import Store
from .. import config, youtube_live
from .broadcast import title_on_active


class YouTubeMixin:
    """The broadcast's title and settings on YouTube (state on runner.Stream)."""

    def update_broadcast(self, chosen: dict) -> bool:
        """The video's settings changed while live (title, description, tags, category, privacy...): changed on the
        broadcast going out straight away. False when there's none of Farmhand's own (a pasted key)."""
        with self._lock:
            b = self._broadcast if self._wanted.is_set() else None
        if not b:
            return False
        self.title_set(b.update(chosen))
        return True

    def send_to_youtube(self, db: Store, chosen: dict, text_changed: bool = True, asked: bool = False) -> None:
        """The YouTube settings (`chosen`) saved while live: onto Farmhand's own broadcast, all of them; live on a pasted
        key, just the title and description, on the broadcast YouTube made (when they changed, or `asked`: the page's
        button). Asked, ValueError says why it can't be tried; otherwise that's left quietly. status.title says how
        it went."""
        if config.settings.test_destination:  # (being tried out: YouTube is never sent anything)
            return
        if self.update_broadcast(chosen) or not text_changed:
            return
        if not asked and not (youtube_live.credentials(db) and (chosen["title"] or chosen["description"])):
            return
        self.title_set(title_on_active(db, chosen))

    def _said_by_youtube(self, gen: int, outcome: dict) -> None:
        with self._lock:
            if self._current(gen):
                self._title = outcome

    def title_set(self, outcome: dict) -> None:
        """What setting the YouTube title came to, when done from the page while live."""
        with self._lock:
            if self._wanted.is_set():
                self._title = outcome
