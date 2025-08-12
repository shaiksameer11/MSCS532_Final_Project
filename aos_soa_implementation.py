import time
import random
import numpy as np
import matplotlib.pyplot as plt
from typing import List
import sys

class Particle:
    """
    Represents a single particle with position, mass, and velocity.
    Used for Array of Structures (AoS) implementation.
    """
    def __init__(self, x: float, y: float, z: float, mass: float, velocity: float):
        self.x = x
        self.y = y
        self.z = z
        self.mass = mass
        self.velocity = velocity

    def distance_from_origin(self) -> float:
        """Calculate distance from origin"""
        return (self.x**2 + self.y**2 + self.z**2)**0.5

    def kinetic_energy(self) -> float:
        """Calculate kinetic energy"""
        return 0.5 * self.mass * self.velocity**2

class ParticleSystemAoS:
    """
    Array of Structures implementation.
    Stores particles as an array of Particle objects.
    """
    def __init__(self, size: int):
        self.particles: List[Particle] = []
        self.size = size
        self._initialize_particles()

    def _initialize_particles(self):
        """Initialize particles with random data"""
        for _ in range(self.size):
            particle = Particle(
                x=random.uniform(-100, 100),
                y=random.uniform(-100, 100),
                z=random.uniform(-100, 100),
                mass=random.uniform(1, 10),
                velocity=random.uniform(0, 50)
            )
            self.particles.append(particle)

    def calculate_all_distances(self) -> List[float]:
        """Calculate distance from origin for all particles"""
        distances = []
        for particle in self.particles:
            distances.append(particle.distance_from_origin())
        return distances

    def calculate_all_kinetic_energies(self) -> List[float]:
        """Calculate kinetic energy for all particles"""
        energies = []
        for particle in self.particles:
            energies.append(particle.kinetic_energy())
        return energies

    def get_all_x_coordinates(self) -> List[float]:
        """Get only X coordinates (inefficient in AoS)"""
        x_coords = []
        for particle in self.particles:
            x_coords.append(particle.x)
        return x_coords

    def update_positions(self, dt: float):
        """Update all particle positions"""
        for particle in self.particles:
            particle.x += particle.velocity * dt * 0.1
            particle.y += particle.velocity * dt * 0.1
            particle.z += particle.velocity * dt * 0.1

class ParticleSystemSoA:
    """
    Structure of Arrays implementation.
    Stores each data type in separate arrays.
    """
    def __init__(self, size: int):
        self.size = size
        # Separate arrays for each data type
        self.x = np.zeros(size, dtype=np.float64)
        self.y = np.zeros(size, dtype=np.float64)
        self.z = np.zeros(size, dtype=np.float64)
        self.mass = np.zeros(size, dtype=np.float64)
        self.velocity = np.zeros(size, dtype=np.float64)
        self._initialize_particles()

    def _initialize_particles(self):
        """Initialize particles with random data"""
        self.x[:] = np.random.uniform(-100, 100, self.size)
        self.y[:] = np.random.uniform(-100, 100, self.size)
        self.z[:] = np.random.uniform(-100, 100, self.size)
        self.mass[:] = np.random.uniform(1, 10, self.size)
        self.velocity[:] = np.random.uniform(0, 50, self.size)

    def calculate_all_distances(self) -> np.ndarray:
        """Calculate distance from origin for all particles"""
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)

    def calculate_all_kinetic_energies(self) -> np.ndarray:
        """Calculate kinetic energy for all particles"""
        return 0.5 * self.mass * self.velocity**2

    def get_all_x_coordinates(self) -> np.ndarray:
        """Get only X coordinates (very efficient in SoA)"""
        return self.x.copy()

    def update_positions(self, dt: float):
        """Update all particle positions"""
        delta = self.velocity * dt * 0.1
        self.x += delta
        self.y += delta
        self.z += delta

def time_function(func, *args, **kwargs):
    """Measure execution time of a function"""
    start_time = time.perf_counter()
    result = func(*args, **kwargs)
    end_time = time.perf_counter()
    return end_time - start_time, result

def run_performance_comparison(size: int):
    """
    Run performance comparison between AoS and SoA implementations
    """
    print(f"\n=== Performance Comparison for {size:,} particles ===")

    # Create both systems
    print("Creating particle systems...")
    aos_time, aos_system = time_function(ParticleSystemAoS, size)
    soa_time, soa_system = time_function(ParticleSystemSoA, size)

    print(f"AoS creation time: {aos_time:.4f} seconds")
    print(f"SoA creation time: {soa_time:.4f} seconds")

    # Test 1: Calculate all distances (uses all position data)
    print("\nTest 1: Calculate all distances from origin")
    aos_dist_time, aos_distances = time_function(aos_system.calculate_all_distances)
    soa_dist_time, soa_distances = time_function(soa_system.calculate_all_distances)

    print(f"AoS distance calculation: {aos_dist_time:.4f} seconds")
    print(f"SoA distance calculation: {soa_dist_time:.4f} seconds")
    print(f"SoA speedup: {aos_dist_time / soa_dist_time:.2f}x")

    # Test 2: Calculate kinetic energies (uses mass and velocity)
    print("\nTest 2: Calculate all kinetic energies")
    aos_energy_time, aos_energies = time_function(aos_system.calculate_all_kinetic_energies)
    soa_energy_time, soa_energies = time_function(soa_system.calculate_all_kinetic_energies)

    print(f"AoS energy calculation: {aos_energy_time:.4f} seconds")
    print(f"SoA energy calculation: {soa_energy_time:.4f} seconds")
    print(f"SoA speedup: {aos_energy_time / soa_energy_time:.2f}x")

    # Test 3: Get X coordinates only (most efficient for SoA)
    print("\nTest 3: Get all X coordinates")
    aos_x_time, aos_x = time_function(aos_system.get_all_x_coordinates)
    soa_x_time, soa_x = time_function(soa_system.get_all_x_coordinates)

    print(f"AoS X coordinate access: {aos_x_time:.4f} seconds")
    print(f"SoA X coordinate access: {soa_x_time:.4f} seconds")
    print(f"SoA speedup: {aos_x_time / soa_x_time:.2f}x")

    # Test 4: Position updates
    print("\nTest 4: Update all positions")
    aos_update_time, _ = time_function(aos_system.update_positions, 0.1)
    soa_update_time, _ = time_function(soa_system.update_positions, 0.1)

    print(f"AoS position update: {aos_update_time:.4f} seconds")
    print(f"SoA position update: {soa_update_time:.4f} seconds")
    print(f"SoA speedup: {aos_update_time / soa_update_time:.2f}x")

    return {
        'size': size,
        'distance_speedup': aos_dist_time / soa_dist_time,
        'energy_speedup': aos_energy_time / soa_energy_time,
        'x_access_speedup': aos_x_time / soa_x_time,
        'update_speedup': aos_update_time / soa_update_time,
        'aos_times': {
            'distance': aos_dist_time,
            'energy': aos_energy_time,
            'x_access': aos_x_time,
            'update': aos_update_time
        },
        'soa_times': {
            'distance': soa_dist_time,
            'energy': soa_energy_time,
            'x_access': soa_x_time,
            'update': soa_update_time
        }
    }

def demonstrate_cache_behavior():
    """
    Demonstrate cache behavior differences between AoS and SoA
    """
    print("\n=== Cache Behavior Demonstration ===")
    print("This demonstrates why SoA is more cache-efficient:")
    print()
    print("AoS Memory Layout (accessing only X coordinates):")
    print("Cache Line 1: [x1, y1, z1, m1] [v1, x2, y2, z2] [m2, v2, x3, y3] [z3, m3, v3, x4]")
    print("                ^              ^                    ^             ^")
    print("              Used          Used                 Used          Used")
    print("Cache efficiency: 4/16 = 25% (only 4 X values out of 16 loaded values)")
    print()
    print("SoA Memory Layout (accessing only X coordinates):")
    print("Cache Line 1: [x1, x2, x3, x4] [x5, x6, x7, x8] [x9, x10, x11, x12] [x13, x14, x15, x16]")
    print("                ^   ^   ^   ^    ^   ^   ^   ^     ^    ^    ^    ^     ^    ^    ^    ^")
    print("              Used Used Used Used All Used          All Used             All Used")
    print("Cache efficiency: 16/16 = 100% (all 16 values are X coordinates)")

def create_performance_visualization(results_list):
    """
    Create visualization of performance results
    """
    try:
        sizes = [r['size'] for r in results_list]
        distance_speedups = [r['distance_speedup'] for r in results_list]
        energy_speedups = [r['energy_speedup'] for r in results_list]
        x_access_speedups = [r['x_access_speedup'] for r in results_list]
        update_speedups = [r['update_speedup'] for r in results_list]

        plt.figure(figsize=(12, 8))

        plt.subplot(2, 2, 1)
        plt.plot(sizes, distance_speedups, 'b-o', label='Distance calculation')
        plt.xlabel('Number of particles')
        plt.ylabel('SoA speedup (x)')
        plt.title('Distance Calculation Speedup')
        plt.grid(True)
        plt.xscale('log')

        plt.subplot(2, 2, 2)
        plt.plot(sizes, energy_speedups, 'r-o', label='Energy calculation')
        plt.xlabel('Number of particles')
        plt.ylabel('SoA speedup (x)')
        plt.title('Energy Calculation Speedup')
        plt.grid(True)
        plt.xscale('log')

        plt.subplot(2, 2, 3)
        plt.plot(sizes, x_access_speedups, 'g-o', label='X coordinate access')
        plt.xlabel('Number of particles')
        plt.ylabel('SoA speedup (x)')
        plt.title('X Coordinate Access Speedup')
        plt.grid(True)
        plt.xscale('log')

        plt.subplot(2, 2, 4)
        plt.plot(sizes, update_speedups, 'm-o', label='Position update')
        plt.xlabel('Number of particles')
        plt.ylabel('SoA speedup (x)')
        plt.title('Position Update Speedup')
        plt.grid(True)
        plt.xscale('log')

        plt.tight_layout()
        plt.savefig('aos_soa_performance_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()

    except ImportError:
        print("Matplotlib not available - skipping visualization")

def main():
    """
    Main function to run all tests and demonstrations
    """
    print("HPC Data Structure Optimization: AoS vs SoA Comparison")
    print("=" * 60)

    # Demonstrate cache behavior concept
    demonstrate_cache_behavior()

    # Performance comparison with different sizes
    test_sizes = [1000, 5000, 10000, 50000, 100000]
    results = []

    for size in test_sizes:
        try:
            result = run_performance_comparison(size)
            results.append(result)
        except MemoryError:
            print(f"Skipping size {size} due to memory limitations")
            break
        except KeyboardInterrupt:
            print("Performance testing interrupted by user")
            break

    # Create visualization if we have results
    if results:
        print("\nCreating performance visualization...")
        create_performance_visualization(results)

    # Summary
    print("\n=== Summary ===")
    print("The Structure of Arrays (SoA) optimization provides significant benefits:")
    print("1. Better cache utilization when accessing specific data fields")
    print("2. Reduced memory bandwidth requirements")
    print("3. Better vectorization opportunities")
    print("4. More predictable memory access patterns")
    print()
    print("However, AoS may be better when:")
    print("1. All fields of an object are frequently accessed together")
    print("2. Object-oriented design is more important than performance")
    print("3. The number of objects is small")

if __name__ == "__main__":
    # Set random seed for reproducible results
    random.seed(42)
    np.random.seed(42)

    # Run the main demonstration
    main()