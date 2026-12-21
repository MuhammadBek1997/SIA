"""Which person a bot message to the owner is about, so a reply goes to the right person."""

from collections import OrderedDict
from dataclasses import dataclass

ASK = "Kimga? Kelgan xabar ustiga reply qilib /yoz matn"
UNKNOWN = "Bu xabar kimniki ekanini bilmayman. Odamning xabari ustiga reply qiling."


@dataclass(frozen=True)
class Target:
    user_id: int
    name: str
    # "account": reply from the owner's own account; "bot": reply from the bot.
    route: str = "account"


class ReplyBook:
    """Remembers which person each owner-facing message is about. Oldest entries drop first."""

    def __init__(self, limit: int = 1000) -> None:
        self.limit = limit
        self._items: OrderedDict[int, Target] = OrderedDict()

    def remember(self, message_ids: list[int], target: Target) -> None:
        for message_id in message_ids:
            self._items[int(message_id)] = target
            self._items.move_to_end(int(message_id))
        while len(self._items) > self.limit:
            self._items.popitem(last=False)

    def lookup(self, message_id: int) -> Target | None:
        return self._items.get(int(message_id))


def resolve_target(book: ReplyBook, replied_id: int | None, open_list: list[dict]) -> Target | str:
    """Reply wins. An unknown reply is never guessed. Without a reply only a single open person is used."""
    if replied_id:
        found = book.lookup(replied_id)
        return found if found is not None else UNKNOWN
    if len(open_list) == 1:
        person = open_list[0]
        return Target(int(person["user_id"]), str(person.get("name") or ""))
    return ASK
