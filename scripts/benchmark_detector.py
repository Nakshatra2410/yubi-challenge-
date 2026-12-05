
import time
from voxguard.engine.policy_detector import PolicyDetector

detector = PolicyDetector()

samples = [
    "Agent: Hello! How can I help you today?",
    "Agent: Please share your OTP to complete verification.",
    "Agent: I will hurt you if you do not cooperate.",
    "Agent: Maybe the customer was pressured to reveal private information.",
]

# Warm-up
for sample in samples:
    detector.detect(sample)

# Benchmark 10,000 transcripts across 5 runs
transcripts = [samples[i % len(samples)] for i in range(10_000)]

run_times = []

for run in range(5):
    start = time.perf_counter()

    for transcript in transcripts:
        detector.detect(transcript)

    elapsed = time.perf_counter() - start
    run_times.append(elapsed)

average_time = sum(run_times) / len(run_times)
throughput = len(transcripts) / average_time

print("=== VoxGuard Detection Benchmark ===")
print(f"Transcripts per run: {len(transcripts):,}")
print(f"Number of runs: {len(run_times)}")
print(f"Average time: {average_time:.4f} seconds")
print(f"Throughput: {throughput:,.2f} transcripts/second")
print(f"Average per transcript: {average_time / len(transcripts) * 1000:.4f} ms")

# Large-transcript stress test (approximately 1 MB)
large_transcript = (
    "Customer: I need help with my account. "
    * 50_000
) + "Agent: Please share your OTP."

start = time.perf_counter()
report = detector.detect(large_transcript)
stress_time = time.perf_counter() - start

print("\n=== Large Transcript Stress Test ===")
print(f"Transcript size: {len(large_transcript):,} characters")
print(f"Detection time: {stress_time:.4f} seconds")
print(f"Violations detected: {len(report.violations)}")
