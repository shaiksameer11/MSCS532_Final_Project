"""
Validation tests to ensure correctness of implementations
"""

import numpy as np
import random
from aos_soa_implementation import Particle, ParticleSystemAoS, ParticleSystemSoA

def validate_implementations():
    """
    Validate that AoS and SoA implementations produce identical results
    """
    print("=" * 50)
    print("VALIDATION TESTS")
    print("=" * 50)

    # Test with small, controlled dataset
    size = 100

    # Generate identical test data manually to ensure both systems have same data
    print("Generating identical test data for both systems...")

    # Create test data arrays
    np.random.seed(12345)
    test_x = np.random.uniform(-100, 100, size)
    test_y = np.random.uniform(-100, 100, size)
    test_z = np.random.uniform(-100, 100, size)
    test_mass = np.random.uniform(1, 10, size)
    test_velocity = np.random.uniform(0, 50, size)

    # Create AoS system with controlled data
    aos_system = ParticleSystemAoS(0)  # Create empty system
    aos_system.size = size
    aos_system.particles = []
    for i in range(size):
        particle = Particle(test_x[i], test_y[i], test_z[i], test_mass[i], test_velocity[i])
        aos_system.particles.append(particle)

    # Create SoA system with same data
    soa_system = ParticleSystemSoA(0)  # Create empty system
    soa_system.size = size
    soa_system.x = test_x.copy()
    soa_system.y = test_y.copy()
    soa_system.z = test_z.copy()
    soa_system.mass = test_mass.copy()
    soa_system.velocity = test_velocity.copy()

    print("Test data generated. Starting validation tests...")

    # Test 1: Distance calculations
    print("\nTest 1: Distance Calculations")
    aos_distances = aos_system.calculate_all_distances()
    soa_distances = soa_system.calculate_all_distances()

    # Convert to numpy for comparison
    aos_distances = np.array(aos_distances)

    max_diff = np.max(np.abs(aos_distances - soa_distances))
    print(f"Maximum difference: {max_diff}")
    test1_passed = max_diff < 1e-10
    print(f"Test 1 PASSED: {test1_passed}")

    if not test1_passed:
        print(f"  First few AoS distances: {aos_distances[:5]}")
        print(f"  First few SoA distances: {soa_distances[:5]}")

    # Test 2: Energy calculations
    print("\nTest 2: Energy Calculations")
    aos_energies = aos_system.calculate_all_kinetic_energies()
    soa_energies = soa_system.calculate_all_kinetic_energies()

    aos_energies = np.array(aos_energies)
    max_diff = np.max(np.abs(aos_energies - soa_energies))
    print(f"Maximum difference: {max_diff}")
    test2_passed = max_diff < 1e-10
    print(f"Test 2 PASSED: {test2_passed}")

    if not test2_passed:
        print(f"  First few AoS energies: {aos_energies[:5]}")
        print(f"  First few SoA energies: {soa_energies[:5]}")

    # Test 3: X coordinate access
    print("\nTest 3: X Coordinate Access")
    aos_x = aos_system.get_all_x_coordinates()
    soa_x = soa_system.get_all_x_coordinates()

    aos_x = np.array(aos_x)
    max_diff = np.max(np.abs(aos_x - soa_x))
    print(f"Maximum difference: {max_diff}")
    test3_passed = max_diff < 1e-10
    print(f"Test 3 PASSED: {test3_passed}")

    if not test3_passed:
        print(f"  First few AoS X coords: {aos_x[:5]}")
        print(f"  First few SoA X coords: {soa_x[:5]}")

    # Test 4: Position updates (create fresh copies for this test)
    print("\nTest 4: Position Updates")

    # Reset systems to original state
    aos_system.particles = []
    for i in range(size):
        particle = Particle(test_x[i], test_y[i], test_z[i], test_mass[i], test_velocity[i])
        aos_system.particles.append(particle)

    soa_system.x = test_x.copy()
    soa_system.y = test_y.copy()
    soa_system.z = test_z.copy()
    soa_system.mass = test_mass.copy()
    soa_system.velocity = test_velocity.copy()

    # Store initial positions
    initial_aos_x = aos_system.get_all_x_coordinates()
    initial_soa_x = soa_system.get_all_x_coordinates()

    # Apply same update
    dt = 0.1
    aos_system.update_positions(dt)
    soa_system.update_positions(dt)

    # Get final positions
    final_aos_x = aos_system.get_all_x_coordinates()
    final_soa_x = soa_system.get_all_x_coordinates()

    aos_x = np.array(final_aos_x)
    max_diff = np.max(np.abs(aos_x - final_soa_x))
    print(f"Maximum difference: {max_diff}")
    test4_passed = max_diff < 1e-10
    print(f"Test 4 PASSED: {test4_passed}")

    if not test4_passed:
        print(f"  First few AoS final X: {aos_x[:5]}")
        print(f"  First few SoA final X: {final_soa_x[:5]}")
        # Show the update calculation for debugging
        print(f"  Expected update (first particle): {test_x[0]} + {test_velocity[0]} * {dt} * 0.1 = {test_x[0] + test_velocity[0] * dt * 0.1}")

    # Overall result
    all_passed = test1_passed and test2_passed and test3_passed and test4_passed

    print("\n" + "=" * 50)
    print(f"ALL VALIDATION TESTS {'PASSED' if all_passed else 'FAILED'}")
    if not all_passed:
        print("Note: Failures may be due to floating-point precision differences")
        print("or implementation discrepancies. Check the output above for details.")
    print("=" * 50)

    return all_passed

if __name__ == "__main__":
    validate_implementations()