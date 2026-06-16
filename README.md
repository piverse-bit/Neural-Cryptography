# Adversarial Neural Cryptography

An implementation of the classic Google Brain paper: *"Learning to Protect Communications with Adversarial Neural Cryptography"* (Abadi & Andersen, 2016) in PyTorch.

This project demonstrates how two neural networks (Alice and Bob) can learn to devise a symmetric encryption scheme to shield information from a third network (Eve) acting as a passive eavesdropper, without being hardcoded with any specific cryptographic algorithms.

## How It Works
* **Alice** takes a plaintext $P$ and a secret key $K$ to generate a ciphertext $C$.
* **Bob** takes the ciphertext $C$ and the same secret key $K$ to reconstruct the plaintext $P_{Bob}$.
* **Eve** intercepts the ciphertext $C$ and attempts to reconstruct the plaintext $P_{Eve}$ without knowing $K$.

## Setup & Installation

1. Clone this repository.
2. Install dependencies:
```bash
   pip install -r requirements.txt# Neural-Cryptography
# Neural-Cryptography
