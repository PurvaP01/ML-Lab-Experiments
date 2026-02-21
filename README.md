# ML-Lab-Experiments

## Secure Voting System Based on Blockchain

This repository now includes a Python prototype for a **secure voting system** using a blockchain ledger.

### Features
- Voter registration with hashed credentials.
- One-person-one-vote enforcement.
- Proof-of-work block mining to make vote records tamper-evident.
- Full chain integrity validation.
- Vote tallying and voter-level audit lookup (using hashed voter IDs).

### Files
- `blockchain_voting.py`: Core blockchain voting implementation.
- `tests/test_blockchain_voting.py`: Unit tests for voting flow and security checks.

### Quick start
```bash
python blockchain_voting.py
python -m unittest discover -s tests -p "test_*.py"
```

### Security notes
This is an educational prototype; a production election system would require:
- distributed consensus across independent validator nodes,
- stronger identity proofing and key management,
- hardened infrastructure, external audits, and legal/compliance controls.
