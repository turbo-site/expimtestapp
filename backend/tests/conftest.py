import os
from pathlib import Path

TEST_DB_PATH = Path(__file__).resolve().parent / 'tmp-test.sqlite'
os.environ['EXPIM_DB_PATH'] = str(TEST_DB_PATH)
