"""Lab 01 (W1): Use subprocess.run to execute ping and inspect the result.

Run: python lab01_subprocess_ping.py
"""

import platform
import subprocess


def run_ping(host: str, count: int = 1, timeout_sec: float = 5.0) -> tuple[bool, str]:
    """Run system ping and return (ok, output_text)."""
    count_flag = "-n" if platform.system() == "Windows" else "-c"
    cmd = ["ping", count_flag, str(count), host]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return False, f"ping timeout after {timeout_sec}sec"
    output = (result.stdout or result.stderr or "").strip()
    return result.returncode == 0, output
    

    
    # TODO 1: 调用 subprocess.run(cmd, capture_output=True, 
    # text=True, timeout=timeout_sec, check=False)
    # TODO 2: 如果发生 subprocess.TimeoutExpired，返回 (False, "ping timeout")
    # TODO 3: returncode == 0 返回 (True, stdout)，否则返回 (False, stdout 或 stderr)
    # raise NotImplementedError("请补全 run_ping 函数")


if __name__ == "__main__":
    ok, text = run_ping("127.0.0.1", count=1)
    assert ok is True, f"本地回环应当 ping 通，实际输出: {text}"
    assert text.strip() != "", "输出不应为空"
    print("PASS - lab01 finished! 输出首行:", text.strip().splitlines()[0])
