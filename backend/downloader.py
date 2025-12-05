import subprocess
import shutil
import sys
from pathlib import Path


def process_playlist(task_id: str, url: str, jobs: dict):
    base_dir = Path("temp_downloads") / task_id
    base_dir.mkdir(parents=True, exist_ok=True)

    try:
        print(f"[{task_id}] Starting download for: {url}")
        jobs[task_id]["status"] = "downloading"
        jobs[task_id]["total"] = 1
        jobs[task_id]["progress"] = 0
        jobs[task_id]["current_song"] = "Processing (Check Terminal)..."


        command = [
            sys.executable, "-m", "spotdl",
            url,
            "--output", str(base_dir)
        ]


        print(f"[{task_id}] Running command: {' '.join(command)}")
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace'
        )


        print(f"[{task_id}] STDOUT: {result.stdout}")
        print(f"[{task_id}] STDERR: {result.stderr}")

        if result.returncode != 0:
            # Capture the specific error
            err_msg = result.stderr if result.stderr else result.stdout
            if not err_msg:
                err_msg = "Command failed with no output (Check FFmpeg)"
            raise Exception(err_msg)

        # Zip
        jobs[task_id]["status"] = "zipping"
        zip_name = f"{task_id}"
        zip_path = shutil.make_archive(str(Path("temp_downloads") / zip_name), 'zip', base_dir)

        jobs[task_id]["zip_path"] = zip_path
        jobs[task_id]["status"] = "completed"
        jobs[task_id]["progress"] = 1
        print(f"[{task_id}] Finished successfully.")

    except Exception as e:
        jobs[task_id]["status"] = "failed"
        jobs[task_id]["error"] = str(e)
        print(f"[{task_id}] FAILED: {str(e)}")

    finally:
        if base_dir.exists():
            shutil.rmtree(base_dir)