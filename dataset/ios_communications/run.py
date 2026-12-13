"""Run with PyCharm using config.py defaults inside the social_media project."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from social_media.ios_communications.renderers.runner import cli
if __name__=='__main__':cli()
