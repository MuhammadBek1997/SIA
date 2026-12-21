import unittest
from unittest import mock

from sia import telegram_bot
from sia.replies import ASK, UNKNOWN, ReplyBook, Target, resolve_target

A = {"user_id": 101, "name": "Ali", "text": "salom"}
B = {"user_id": 202, "name": "Vali", "text": "qachon?"}


class ResolveTargetTest(unittest.TestCase):
    def setUp(self) -> None:
        self.book = ReplyBook()
        self.book.remember([10, 11], Target(101, "Ali"))
        self.book.remember([20], Target(202, "Vali"))

    def test_reply_to_a_goes_to_a_even_if_b_wrote_last(self) -> None:
        self.assertEqual(resolve_target(self.book, 10, [A, B]), Target(101, "Ali"))
        self.assertEqual(resolve_target(self.book, 11, [A, B]), Target(101, "Ali"))
        self.assertEqual(resolve_target(self.book, 20, [A, B]), Target(202, "Vali"))

    def test_unknown_reply_is_not_guessed(self) -> None:
        self.assertEqual(resolve_target(self.book, 999, [A]), UNKNOWN)

    def test_no_reply_and_several_people_asks(self) -> None:
        self.assertEqual(resolve_target(self.book, None, [A, B]), ASK)
        self.assertEqual(resolve_target(self.book, None, []), ASK)

    def test_no_reply_and_one_person_uses_that_person(self) -> None:
        self.assertEqual(resolve_target(self.book, None, [B]), Target(202, "Vali"))

    def test_book_drops_oldest_entries(self) -> None:
        book = ReplyBook(limit=2)
        book.remember([1], Target(1, "a"))
        book.remember([2], Target(2, "b"))
        book.remember([3], Target(3, "c"))
        self.assertIsNone(book.lookup(1))
        self.assertEqual(book.lookup(3), Target(3, "c"))


class SendRecordsIdsTest(unittest.TestCase):
    def test_send_returns_ids_of_every_piece(self) -> None:
        answers = iter([{"message_id": 7}, {"message_id": 8}])
        with mock.patch.object(telegram_bot, "_call", side_effect=lambda *a, **k: next(answers)):
            ids = telegram_bot._send(mock.Mock(), 1, "x" * 4500)
        self.assertEqual(ids, [7, 8])

    def test_client_note_is_remembered_for_that_client(self) -> None:
        book = ReplyBook()
        ids = iter(range(50, 60))
        with (
            mock.patch.object(telegram_bot, "_call", side_effect=lambda *a, **k: {"message_id": next(ids)}),
            mock.patch.object(telegram_bot, "upsert", return_value={"auto": False}),
            mock.patch.object(telegram_bot, "office_turn", return_value=("maslahat", "")),
        ):
            telegram_bot._handle_client(
                mock.Mock(), None, {}, 1, {"id": 101, "first_name": "Ali"}, "salom", book
            )
        remembered = [book.lookup(i) for i in range(50, 60) if book.lookup(i)]
        self.assertEqual(remembered, [Target(101, "Ali", "bot")])


if __name__ == "__main__":
    unittest.main()
