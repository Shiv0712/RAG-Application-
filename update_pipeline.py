import subprocess
import sys

print("🔄 Starting update pipeline...")


def run(cmd):
    subprocess.run([sys.executable] + cmd, check=True)


run(["scraper/scrape.py"])
run(["preprocessing/prepare_data.py"])
run(["indexing/build_index.py"])


print("✅ System updated successfully")
