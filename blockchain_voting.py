"""Secure voting system prototype built on a simple blockchain ledger.

This module demonstrates core concepts for a blockchain-based voting system:
- voter registration
- one-person-one-vote enforcement
- tamper-evident chain hashing
- deterministic vote tallying
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Vote:
    voter_id_hash: str
    candidate: str
    timestamp: str


@dataclass(frozen=True)
class Block:
    index: int
    previous_hash: str
    timestamp: str
    vote: Vote
    nonce: int
    hash: str


class VotingBlockchain:
    """A lightweight proof-of-work blockchain for secure vote recording."""

    def __init__(self, difficulty: int = 3) -> None:
        if difficulty < 1:
            raise ValueError("difficulty must be >= 1")

        self.difficulty = difficulty
        self._registered_voters: Dict[str, str] = {}
        self._voted_voter_ids: set[str] = set()
        self.chain: List[Block] = [self._create_genesis_block()]

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _sha256(data: str) -> str:
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    def _create_genesis_block(self) -> Block:
        genesis_vote = Vote(voter_id_hash="GENESIS", candidate="GENESIS", timestamp=self._utc_now())
        block_payload = {
            "index": 0,
            "previous_hash": "0" * 64,
            "timestamp": self._utc_now(),
            "vote": asdict(genesis_vote),
            "nonce": 0,
        }
        block_hash = self._calculate_hash(block_payload)
        return Block(
            index=0,
            previous_hash=block_payload["previous_hash"],
            timestamp=block_payload["timestamp"],
            vote=genesis_vote,
            nonce=0,
            hash=block_hash,
        )

    def register_voter(self, voter_id: str, secret: str) -> str:
        """Register a voter and return a voter token hash.

        `secret` acts as a second factor. Store only hashes in-memory.
        """
        if not voter_id or not secret:
            raise ValueError("voter_id and secret are required")

        voter_token = self._sha256(f"{voter_id}:{secret}")
        self._registered_voters[voter_id] = voter_token
        return voter_token

    def is_registered(self, voter_id: str) -> bool:
        return voter_id in self._registered_voters

    def cast_vote(self, voter_id: str, secret: str, candidate: str) -> Block:
        if not candidate:
            raise ValueError("candidate is required")
        if voter_id not in self._registered_voters:
            raise PermissionError("voter is not registered")
        if self._registered_voters[voter_id] != self._sha256(f"{voter_id}:{secret}"):
            raise PermissionError("invalid voter credentials")
        if voter_id in self._voted_voter_ids:
            raise PermissionError("voter has already cast a ballot")

        vote = Vote(
            voter_id_hash=self._sha256(voter_id),
            candidate=candidate,
            timestamp=self._utc_now(),
        )
        block = self._mine_block(vote)
        self.chain.append(block)
        self._voted_voter_ids.add(voter_id)
        return block

    def _calculate_hash(self, block_payload: Dict[str, object]) -> str:
        serialized = json.dumps(block_payload, sort_keys=True)
        return self._sha256(serialized)

    def _mine_block(self, vote: Vote) -> Block:
        previous = self.chain[-1]
        index = len(self.chain)
        timestamp = self._utc_now()
        nonce = 0
        prefix = "0" * self.difficulty

        while True:
            payload = {
                "index": index,
                "previous_hash": previous.hash,
                "timestamp": timestamp,
                "vote": asdict(vote),
                "nonce": nonce,
            }
            block_hash = self._calculate_hash(payload)
            if block_hash.startswith(prefix):
                return Block(
                    index=index,
                    previous_hash=previous.hash,
                    timestamp=timestamp,
                    vote=vote,
                    nonce=nonce,
                    hash=block_hash,
                )
            nonce += 1

    def validate_chain(self) -> bool:
        prefix = "0" * self.difficulty
        for index in range(1, len(self.chain)):
            current = self.chain[index]
            previous = self.chain[index - 1]

            if current.previous_hash != previous.hash:
                return False

            payload = {
                "index": current.index,
                "previous_hash": current.previous_hash,
                "timestamp": current.timestamp,
                "vote": asdict(current.vote),
                "nonce": current.nonce,
            }
            recomputed_hash = self._calculate_hash(payload)
            if recomputed_hash != current.hash:
                return False
            if not current.hash.startswith(prefix):
                return False

        return True

    def tally_votes(self) -> Dict[str, int]:
        result: Dict[str, int] = {}
        for block in self.chain[1:]:
            candidate = block.vote.candidate
            result[candidate] = result.get(candidate, 0) + 1
        return result

    def audit_vote(self, voter_id: str) -> Optional[Block]:
        voter_id_hash = self._sha256(voter_id)
        for block in self.chain[1:]:
            if block.vote.voter_id_hash == voter_id_hash:
                return block
        return None


if __name__ == "__main__":
    election = VotingBlockchain(difficulty=3)
    election.register_voter("alice", "alice-secret")
    election.register_voter("bob", "bob-secret")

    election.cast_vote("alice", "alice-secret", "Candidate A")
    election.cast_vote("bob", "bob-secret", "Candidate B")

    print("Chain valid:", election.validate_chain())
    print("Tally:", election.tally_votes())
