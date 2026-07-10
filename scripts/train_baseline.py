import argparse
import torch
import torch.nn as nn
import numpy as np
import matplotlib.pyplot as plt
from baseline.models import AliceBobNet, EveNet

def generate_data(batch_size, N, device):
    """Generates random bit vectors encoded as -1.0 and 1.0"""
    bits = torch.randint(0, 2, (batch_size, N), dtype=torch.float32, device=device)
    return bits * 2.0 - 1.0

def main():
    parser = argparse.ArgumentParser(description="Train Adversarial Neural Cryptography Agents")
    parser.add_argument("--N", type=int, default=16, help="Bit-length of the plaintext and key")
    parser.add_argument("--epochs", type=int, default=25000, help="Number of training iterations")
    parser.add_argument("--batch_size", type=int, default=4096, help="Minibatch size for SGD")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training using execution device: {device}")

    # Instantiate agents
    alice = AliceBobNet(args.N).to(device)
    bob = AliceBobNet(args.N).to(device)
    eve = EveNet(args.N).to(device)

    # Optimizers (Paper uses Adam with fixed learning rate 0.0008)
    optimizer_alice_bob = torch.optim.Adam(list(alice.parameters()) + list(bob.parameters()), lr=0.0008)
    optimizer_eve = torch.optim.Adam(eve.parameters(), lr=0.0008)

    # Logging metrics
    history_bob_errors = []
    history_eve_errors = []

    print("Starting adversarial training loop...")
    for step in range(args.epochs):
        
        # --------------------------------------------------
        #  Step 1: Train Alice and Bob (1 Minibatch step)
        # --------------------------------------------------
        alice.train(); bob.train(); eve.eval()
        
        plaintext = generate_data(args.batch_size, args.N, device)
        key = generate_data(args.batch_size, args.N, device)
        
        optimizer_alice_bob.zero_grad()
        
        ciphertext = alice(plaintext, key)
        bob_output = bob(ciphertext, key)
        eve_output = eve(ciphertext)
        
        # Losses based on L1 distance
        bob_loss = torch.mean(torch.abs(plaintext - bob_output))
        eve_loss = torch.mean(torch.abs(plaintext - eve_output))
        
        # Alice/Bob combined quadratic adversary objective function
        # Minimizing this forces eve_loss to approach random guessing baseline (N/2 elements wrong)
        alice_bob_loss = bob_loss + (1.0 - eve_loss) ** 2
        
        alice_bob_loss.backward()
        optimizer_alice_bob.step()

        # --------------------------------------------------
        #  Step 2: Train Eve (2 Minibatch steps)
        # --------------------------------------------------
        alice.eval(); eve.train()
        for _ in range(2):
            plaintext_eve = generate_data(args.batch_size, args.N, device)
            key_eve = generate_data(args.batch_size, args.N, device)
            
            optimizer_eve.zero_grad()
            
            # Detach ciphertext so gradients don't leak back to mutate Alice
            with torch.no_grad():
                ciphertext_eve = alice(plaintext_eve, key_eve)
                
            eve_output_pred = eve(ciphertext_eve)
            eve_loss_real = torch.mean(torch.abs(plaintext_eve - eve_output_pred))
            
            eve_loss_real.backward()
            optimizer_eve.step()

        # --------------------------------------------------
        #  Metric Tracking (Calculate exact bit errors)
        # --------------------------------------------------
        if step % 100 == 0 or step == args.epochs - 1:
            with torch.no_grad():
                # Measure bit classification error rate based on sign mapping
                bob_bits_wrong = torch.mean((torch.sign(plaintext) != torch.sign(bob_output)).float()).item() * args.N
                eve_bits_wrong = torch.mean((torch.sign(plaintext) != torch.sign(eve_output)).float()).item() * args.N
                
                history_bob_errors.append(bob_bits_wrong)
                history_eve_errors.append(eve_bits_wrong)
                
            if step % 1000 == 0:
                print(f"Step {step:5d}/{args.epochs} | Bob Bits Wrong: {bob_bits_wrong:.2f}/{args.N} | Eve Bits Wrong: {eve_bits_wrong:.2f}/{args.N}")

    # Generate and save metrics plot
    plt.figure(figsize=(10, 6))
    steps_axis = np.arange(0, len(history_bob_errors)) * 100
    plt.plot(steps_axis, history_bob_errors, label='Bob Error', color='crimson')
    plt.plot(steps_axis, history_eve_errors, label='Eve Error', color='mediumseagreen')
    plt.axhline(y=args.N/2, color='gray', linestyle='--', label='Random Guessing Baseline')
    plt.xlabel('Training Steps')
    plt.ylabel(f'Bits Wrong (of {args.N})')
    plt.title('Evolution of Neural Cryptography Agent Errors')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('training_errors.png')
    print("Training finished successfully. Metric plot saved as 'training_errors.png'.")

if __name__ == "__main__":
    main()
