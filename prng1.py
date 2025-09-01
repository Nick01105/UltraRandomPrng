import numpy as np
import hashlib
from scipy.integrate import solve_ivp

class UltraRandomPRNG:
    def __init__(self):
        # Hamiltonian Conservative Chaotic System (4D Euler equations)
        self.state_hccs = np.array([1.0, 1.0, 1.0, 1.0])
        # Composite chaotic system with perturbation
        self.logistic_state = 0.3
        self.tent_state = 0.7
        # Li-Yorke chaos surjective mapping parameters
        self.a, self.b = 3.8, 0.2
        # Advanced extraction parameters
        self.quantum_walk_position = 0
        self.poincare_threshold = 0.5
        # Multiple feedback systems
        self.feedback_history = np.zeros(16)
        self.perturbation_counter = 0

    def hamiltonian_conservative_system(self, t, state):
        x1, x2, x3, x4 = state
        I1, I2, I3 = 2.0, 1.0, 3.0
        dx1 = ((I2 - I3) / I1) * x2 * x3
        dx2 = ((I3 - I1) / I2) * x3 * x1
        dx3 = ((I1 - I2) / I3) * x1 * x2
        dx4 = 0.1 * (x1**2 + x2**2 + x3**2)
        return [dx1, dx2, dx3, dx4]

    def perturbation_algorithm(self, base_value):
        p1 = 4.0 * self.logistic_state * (1 - self.logistic_state)
        p2 = 2 * self.tent_state if self.tent_state < 0.5 else 2 * (1 - self.tent_state)
        self.logistic_state = p1
        self.tent_state = p2
        ly_chaos = self.a * base_value * (1 - base_value) + self.b * np.sin(2 * np.pi * base_value)
        return (base_value + 0.1 * p1 + 0.1 * p2 + 0.05 * ly_chaos) % 1.0

    def poincare_section_extraction(self, state):
        x1, x2, x3, x4 = state
        bits1 = []
        if abs(x1) > self.poincare_threshold:
            bits1.append(1 if x2 > 0 else 0)
        if abs(x2) > self.poincare_threshold:
            bits1.append(1 if x3 > 0 else 0)
        if abs(x3) > self.poincare_threshold:
            bits1.append(1 if x4 > 0 else 0)
        if abs(x4) > self.poincare_threshold:
            bits1.append(1 if x1 > 0 else 0)
        energy = x1**2 + x2**2 + x3**2 + x4**2
        energy_frac = (energy % 1.0)
        bits2 = [(int(energy_frac * (2**i)) % 2) for i in range(4)]
        return bits1 + bits2

    def quantum_walk_composition(self, chaotic_bits):
        if np.random.random() > 0.5:
            self.quantum_walk_position += 1
        else:
            self.quantum_walk_position -= 1
        walk_influence = abs(self.quantum_walk_position) % 256
        composed_bits = []
        for i, bit in enumerate(chaotic_bits):
            quantum_bit = (walk_influence >> (i % 8)) & 1
            composed_bits.append(bit ^ quantum_bit)
        return composed_bits

    def advanced_bit_balancing(self, raw_bits):
        if len(raw_bits) < 8:
            return raw_bits
        corrected = []
        i = 0
        while i < len(raw_bits) - 1:
            if raw_bits[i] != raw_bits[i+1]:
                corrected.append(raw_bits[i])
            i += 2
        while len(corrected) < len(raw_bits) // 2:
            hash_input = bytes(raw_bits + corrected)
            hash_bits = list(hashlib.sha256(hash_input).digest()[:4])
            for byte in hash_bits:
                for bit_pos in range(8):
                    corrected.append((byte >> bit_pos) & 1)
                    if len(corrected) >= len(raw_bits) // 2:
                        break
                if len(corrected) >= len(raw_bits) // 2:
                    break
        return corrected[:len(raw_bits)]

    def generate_ultra_random_bytes(self, count=100):
        random_bytes = []
        for iteration in range(count):
            # Step 1: Evolve HCCS
            sol = solve_ivp(
                self.hamiltonian_conservative_system,
                [0, 0.01],
                self.state_hccs,
                dense_output=True
            )
            self.state_hccs = sol.y[:, -1]
            # Step 2: Apply perturbation algorithm
            perturbed_state = [self.perturbation_algorithm(x) for x in self.state_hccs]
            # Step 3: Poincaré section bit extraction
            poincare_bits = self.poincare_section_extraction(perturbed_state)
            # Step 4: Quantum walk composition
            composed_bits = self.quantum_walk_composition(poincare_bits)
            # Step 5: Advanced bit balancing
            balanced_bits = self.advanced_bit_balancing(composed_bits)
            # Step 6: Feedback and history integration
            self.feedback_history = np.roll(self.feedback_history, 1)
            if balanced_bits:
                self.feedback_history[0] = sum(balanced_bits) % 256
            # Step 7: Final byte generation with multiple entropy sources
            entropy_sources = [
                sum(balanced_bits) % 256 if balanced_bits else 0,
                int(abs(perturbed_state[0] * 256)) % 256,
                int(abs(perturbed_state[1] * 256)) % 256,
                int(self.feedback_history[0]) % 256,
                abs(self.quantum_walk_position) % 256
            ]
            final_byte = 0
            for i, source in enumerate(entropy_sources):
                final_byte ^= ((source << i) | (source >> (8-i))) & 0xFF
            # Additional hash-based post-processing every 8 bytes
            if iteration % 8 == 7 and len(random_bytes) >= 7:
                chunk = random_bytes[-7:] + [final_byte]
                hashed = list(hashlib.sha256(bytes(chunk)).digest()[:8])
                random_bytes[-7:] = hashed[:-1]
                final_byte = hashed[-1]
            random_bytes.append(final_byte)
            # Adaptive threshold adjustment for better balance
            if iteration % 50 == 0 and iteration > 0:
                recent_bits = []
                for byte in random_bytes[-50:]:
                    recent_bits.extend([int(b) for b in format(byte, '08b')])
                bit_balance = sum(recent_bits) / len(recent_bits)
                if bit_balance < 0.48:
                    self.poincare_threshold *= 0.95
                elif bit_balance > 0.52:
                    self.poincare_threshold *= 1.05
                self.poincare_threshold = max(0.1, min(0.9, self.poincare_threshold))
        return random_bytes

if __name__ == "__main__":
    prng = UltraRandomPRNG()
    print("Generating 1,250,000 random bytes (10,000,000 bits) for NIST testing...")
    data = prng.generate_ultra_random_bytes(1_250_000)  # 1,250,000 bytes = 10,000,000 bits

    # Write as ASCII bits for NIST STS
    with open('prng_nist.txt', 'w') as f:
        for byte in data:
            f.write(f"{byte:08b}")  # Write 8 bits per byte as string

    print("Done! Output written to prng_nist.txt")
