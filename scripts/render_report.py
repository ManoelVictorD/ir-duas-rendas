#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ir_duas_rendas.report import render

if __name__ == "__main__":
    print("relatório:", render())
