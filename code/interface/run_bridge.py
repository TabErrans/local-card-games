"""Run the project's local game process from any working directory."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.local_bridge import main

if __name__=='__main__':main()
