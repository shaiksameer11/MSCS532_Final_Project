"""
Memory usage analysis for AoS vs SoA comparison
"""

import sys
import numpy as np
from aos_soa_implementation import Particle, ParticleSystemAoS, ParticleSystemSoA

try:
    import psutil
    import os
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    print("psutil not available - memory analysis will be limited")

def detailed_memory_analysis():
    """
    Perform detailed memory usage analysis
    """
    print("=== Detailed Memory Analysis ===")

    sizes = [1000, 5000, 10000, 20000]

    for size in sizes:
        print(f"\nAnalyzing memory usage for {size:,} particles:")

        if PSUTIL_AVAILABLE:
            try:
                # Force garbage collection to get cleaner measurements
                import gc
                gc.collect()

                # Measure AoS memory usage
                process = psutil.Process(os.getpid())
                initial_memory = process.memory_info().rss

                aos_system = ParticleSystemAoS(size)
                gc.collect()  # Force garbage collection
                aos_memory = process.memory_info().rss
                aos_usage = max(0, aos_memory - initial_memory)

                # Clear AoS system and measure baseline again
                del aos_system
                gc.collect()
                baseline_memory = process.memory_info().rss

                # Measure SoA memory usage
                soa_system = ParticleSystemSoA(size)
                gc.collect()  # Force garbage collection
                soa_memory = process.memory_info().rss
                soa_usage = max(0, soa_memory - baseline_memory)

                # Ensure we have valid measurements
                if aos_usage == 0:
                    aos_usage = estimate_aos_memory(size)
                    print(f"  AoS memory usage: ~{aos_usage:,} bytes (estimated)")
                else:
                    print(f"  AoS memory usage: {aos_usage:,} bytes ({aos_usage/1024/1024:.2f} MB)")

                if soa_usage == 0:
                    soa_usage = estimate_soa_memory(size)
                    print(f"  SoA memory usage: ~{soa_usage:,} bytes (estimated)")
                else:
                    print(f"  SoA memory usage: {soa_usage:,} bytes ({soa_usage/1024/1024:.2f} MB)")

                # Calculate efficiency ratio safely
                if soa_usage > 0:
                    efficiency_ratio = aos_usage / soa_usage
                    if efficiency_ratio > 1:
                        print(f"  Memory efficiency: {efficiency_ratio:.2f}x (AoS uses more)")
                    else:
                        print(f"  Memory efficiency: {1/efficiency_ratio:.2f}x (SoA uses more)")
                else:
                    print("  Memory efficiency: Cannot calculate (measurement error)")

                # Per-particle analysis
                print(f"  AoS per particle: {aos_usage / size:.1f} bytes")
                print(f"  SoA per particle: {soa_usage / size:.1f} bytes")

                del soa_system
                gc.collect()

            except Exception as e:
                print(f"  Error in memory measurement: {e}")
                print("  Falling back to estimation method...")
                estimate_memory_usage(size)
        else:
            estimate_memory_usage(size)

def estimate_aos_memory(size):
    """Estimate AoS memory usage"""
    # Each Particle object has overhead + 5 float values
    particle_overhead = sys.getsizeof(Particle(1.0, 1.0, 1.0, 1.0, 1.0))
    return particle_overhead * size

def estimate_soa_memory(size):
    """Estimate SoA memory usage"""
    # 5 NumPy arrays of float64
    array_size = sys.getsizeof(np.zeros(size, dtype=np.float64))
    return array_size * 5

def estimate_memory_usage(size):
    """Fallback estimation method"""
    aos_estimated = estimate_aos_memory(size)
    soa_estimated = estimate_soa_memory(size)

    print(f"  Estimated AoS usage: {aos_estimated:,} bytes ({aos_estimated/1024/1024:.2f} MB)")
    print(f"  Estimated SoA usage: {soa_estimated:,} bytes ({soa_estimated/1024/1024:.2f} MB)")

    efficiency_ratio = aos_estimated / soa_estimated
    if efficiency_ratio > 1:
        print(f"  Estimated efficiency: {efficiency_ratio:.2f}x (AoS uses more)")
    else:
        print(f"  Estimated efficiency: {1/efficiency_ratio:.2f}x (SoA uses more)")

    print(f"  AoS per particle: {aos_estimated / size:.1f} bytes")
    print(f"  SoA per particle: {soa_estimated / size:.1f} bytes")

def cache_simulation():
    """
    Simulate cache behavior for educational purposes
    """
    print("\n=== Cache Behavior Simulation ===")

    cache_line_size = 64  # bytes
    float_size = 8        # bytes (64-bit float)
    values_per_line = cache_line_size // float_size  # 8 values per cache line

    print(f"Cache line size: {cache_line_size} bytes")
    print(f"Float size: {float_size} bytes")
    print(f"Values per cache line: {values_per_line}")

    # Simulate accessing X coordinates
    num_particles = 32
    print(f"\nSimulating access to X coordinates of {num_particles} particles:")

    # AoS simulation
    print("\nArray of Structures (AoS):")
    print("Memory layout: [x₁,y₁,z₁,m₁,v₁, x₂,y₂,z₂,m₂,v₂, x₃,y₃,z₃,m₃,v₃, ...]")

    aos_cache_lines_used = 0
    aos_useful_values = 0

    for i in range(num_particles):
        # Each particle takes 5 floats
        particle_start = i * 5
        cache_line = particle_start // values_per_line

        if i == 0 or cache_line != (particle_start - 5) // values_per_line:
            aos_cache_lines_used += 1

        aos_useful_values += 1  # We use 1 X value per particle

    aos_total_values_loaded = aos_cache_lines_used * values_per_line
    aos_efficiency = aos_useful_values / aos_total_values_loaded * 100

    print(f"Cache lines used: {aos_cache_lines_used}")
    print(f"Total values loaded: {aos_total_values_loaded}")
    print(f"Useful values: {aos_useful_values}")
    print(f"Cache efficiency: {aos_efficiency:.1f}%")

    # SoA simulation
    print("\nStructure of Arrays (SoA):")
    print("Memory layout: [x₁,x₂,x₃,x₄,x₅,x₆,x₇,x₈, x₉,x₁₀,x₁₁,x₁₂,x₁₃,x₁₄,x₁₅,x₁₆, ...]")

    soa_cache_lines_used = (num_particles + values_per_line - 1) // values_per_line
    soa_total_values_loaded = soa_cache_lines_used * values_per_line
    soa_useful_values = num_particles
    soa_efficiency = soa_useful_values / soa_total_values_loaded * 100

    print(f"Cache lines used: {soa_cache_lines_used}")
    print(f"Total values loaded: {soa_total_values_loaded}")
    print(f"Useful values: {soa_useful_values}")
    print(f"Cache efficiency: {soa_efficiency:.1f}%")

    print(f"\nEfficiency improvement: {soa_efficiency / aos_efficiency:.1f}x")

if __name__ == "__main__":
    detailed_memory_analysis()
    cache_simulation()