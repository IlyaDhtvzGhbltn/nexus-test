import os
import shutil
import subprocess
import sys

import pytest

SCENARIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobber_scenario.py")


def test_jobber_pipeline():
    rabbitmq_url = os.environ.get("JOBBER_TEST_RABBITMQ_URL") or ""
    if not rabbitmq_url:
        pytest.skip("RABBITMQ_URL не задан — конвейерный тест пропущен")
    trivy = os.environ.get("TRIVY_PATH", "trivy")
    if shutil.which(trivy) is None:
        pytest.skip(f"trivy не найден ({trivy}) — конвейерный тест пропущен")

    env = dict(os.environ)
    env["RABBITMQ_URL"] = rabbitmq_url
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [sys.executable, SCENARIO],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,  # первый запуск Trivy качает базу уязвимостей
        env=env,
    )
    assert result.returncode == 0, f"\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    assert "ALL" in result.stdout and "CHECKS PASSED" in result.stdout, result.stdout
