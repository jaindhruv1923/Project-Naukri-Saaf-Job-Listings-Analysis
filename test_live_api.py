"""
Naukri Saaf — API Verification Runner (Root Shim)
Delegates execution to scripts/test_live_api.py.
"""
import os
import sys
import subprocess

if __name__ == "__main__":
    target_script = os.path.join(os.path.dirname(__file__), "scripts", "test_live_api.py")
    if not os.path.isfile(target_script):
        sys.stderr.write(f"Error: Target script not found at {target_script}\n")
        sys.exit(1)
    execution_result = subprocess.run([sys.executable, target_script, *sys.argv[1:]])
    sys.exit(execution_result.returncode)
