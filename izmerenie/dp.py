# Run discprobe with a higher cache-hit threshold (USB SuperDrive answers from cache in ~3.3 ms).
import os, runpy, sys
repo = os.environ["DP_REPO"]
sys.path.insert(0, repo)
import discprobe.timing as t
t.CACHE_HIT_US = float(os.environ.get("DP_CACHE_US", "10000"))
sys.argv = ["discprobe"] + sys.argv[1:]
os.chdir(repo)
runpy.run_module("discprobe", run_name="__main__")
