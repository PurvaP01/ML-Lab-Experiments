import unittest

from blockchain_voting import VotingBlockchain, Block, Vote


class VotingBlockchainTest(unittest.TestCase):
    def setUp(self) -> None:
        self.chain = VotingBlockchain(difficulty=2)
        self.chain.register_voter("voter1", "s1")
        self.chain.register_voter("voter2", "s2")

    def test_cast_vote_and_tally(self) -> None:
        self.chain.cast_vote("voter1", "s1", "Alice")
        self.chain.cast_vote("voter2", "s2", "Bob")

        self.assertEqual(self.chain.tally_votes(), {"Alice": 1, "Bob": 1})
        self.assertTrue(self.chain.validate_chain())

    def test_double_voting_blocked(self) -> None:
        self.chain.cast_vote("voter1", "s1", "Alice")

        with self.assertRaises(PermissionError):
            self.chain.cast_vote("voter1", "s1", "Bob")

    def test_invalid_secret_blocked(self) -> None:
        with self.assertRaises(PermissionError):
            self.chain.cast_vote("voter1", "wrong", "Alice")

    def test_tamper_detection(self) -> None:
        self.chain.cast_vote("voter1", "s1", "Alice")
        self.chain.cast_vote("voter2", "s2", "Alice")

        block = self.chain.chain[1]
        tampered_vote = Vote(
            voter_id_hash=block.vote.voter_id_hash,
            candidate="Mallory",
            timestamp=block.vote.timestamp,
        )
        self.chain.chain[1] = Block(
            index=block.index,
            previous_hash=block.previous_hash,
            timestamp=block.timestamp,
            vote=tampered_vote,
            nonce=block.nonce,
            hash=block.hash,
        )

        self.assertFalse(self.chain.validate_chain())


if __name__ == "__main__":
    unittest.main()
