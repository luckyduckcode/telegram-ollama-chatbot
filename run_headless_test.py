"""Run the headless runner in a subprocess with a bounded timeout.

Defaults to 300 seconds (5 minutes) but can be overridden by the
`HEADLESS_TEST_TIMEOUT` environment variable (seconds). This prevents the
test from running forever when `bot.run()` blocks.
"""
import os
import time
import traceback
from multiprocessing import Process

from gui.telegram_ollama_chatbot_gui import run_bot_headless


def _target():
    try:
        run_bot_headless()
    except Exception:
        # If run_bot_headless raises in the child, write traceback to stderr
        traceback.print_exc()


def main():
    # Default timeout 5 minutes
    try:
        timeout = int(os.environ.get('HEADLESS_TEST_TIMEOUT', '300'))
    except Exception:
        timeout = 300

    p = Process(target=_target)
    p.start()
    start = time.time()
    p.join(timeout)
    elapsed = time.time() - start
    if p.is_alive():
        # Test timed out - terminate child and write a short marker
        try:
            p.terminate()
        except Exception:
            pass
        p.join(5)
        print(f"Headless test timed out after {elapsed:.1f}s (limit {timeout}s). Child terminated.")
        # Create a timeout marker in logs for post-mortem
        try:
            import pathlib
            logs = pathlib.Path('logs')
            logs.mkdir(parents=True, exist_ok=True)
            (logs / 'headless_test_timeout.txt').write_text(f"timeout:{timeout}\nelapsed:{elapsed:.1f}\n")
        except Exception:
            pass
        raise SystemExit(2)
    else:
        print(f"Headless test finished in {elapsed:.1f}s")


if __name__ == '__main__':
    main()
