"""Run eSpeak NG and read back its IPA."""

from __future__ import annotations

import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass


@dataclass(frozen=True)
class Engine:
    binary: str
    data_path: str | None = None
    voice: str = "kn"

    @classmethod
    def from_env(cls, binary: str | None = None, data_path: str | None = None) -> Engine:
        binary = binary or os.environ.get("ESPEAK_NG") or shutil.which("espeak-ng")
        if not binary:
            raise SystemExit("espeak-ng not found; pass --espeak or set ESPEAK_NG")
        return cls(binary, data_path or os.environ.get("ESPEAK_DATA_PATH"))

    def _run(self, text: str, *flags: str) -> str:
        env = dict(os.environ)
        if self.data_path:
            env["ESPEAK_DATA_PATH"] = self.data_path
        out = subprocess.run(
            [self.binary, "-q", "-v", self.voice, *flags, text],
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        return " ".join(out.stdout.split())

    def version(self) -> str:
        env = dict(os.environ)
        if self.data_path:
            env["ESPEAK_DATA_PATH"] = self.data_path
        out = subprocess.run([self.binary, "--version"], capture_output=True, text=True, env=env, check=True)
        return out.stdout.split(" Data at:")[0].strip()

    def ipa(self, text: str) -> str:
        return self._run(text, "--ipa")

    def mnemonics(self, text: str) -> str:
        return self._run(text, "-x")

    def read_all(self, texts: list[str], workers: int = 4) -> list[tuple[str, str]]:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(lambda t: (self.ipa(t), self.mnemonics(t)), texts))
