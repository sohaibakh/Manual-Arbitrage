import sys
import os
# Add the parent directory to sys.path to import modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

"""Script to run all tests for the arbitrage system"""
import subprocess
import sys

def run_tests():
    """Run all test files."""
    # Get the parent directory (arbitrage_system)
    parent_dir = os.path.dirname(os.path.abspath(__file__))
    
    test_files = [
        os.path.join(parent_dir, 'test_config.py'),
        os.path.join(parent_dir, 'test_arbitrage_system.py'),
        os.path.join(parent_dir, 'test_manual_verification.py')
    ]
    
    print("Running all tests for the arbitrage system...")
    print("=" * 60)
    
    for test_file in test_files:
        print(f"\nRunning {os.path.basename(test_file)}...")
        print("-" * 40)
        try:
            result = subprocess.run([sys.executable, test_file], 
                                  capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print("ERRORS:", result.stderr)
        except Exception as e:
            print(f"Error running {test_file}: {str(e)}")
    
    print("\n" + "=" * 60)
    print("All tests completed!")

if __name__ == "__main__":
    run_tests()