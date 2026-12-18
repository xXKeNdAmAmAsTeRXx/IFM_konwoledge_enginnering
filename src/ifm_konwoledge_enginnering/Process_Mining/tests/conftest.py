import copy
import json
import sys
from pathlib import Path

import pytest

PROCESS_MINING = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROCESS_MINING / "src"))

SAMPLE_DIR = PROCESS_MINING / "sample_data"

OPIS = {
    "meta": {"name": "Test gmina", "set": "test", "description": "ignored"},
    "export_time": "2023-04-04 05:00:00",
    "activities": [
        {"code": "CR", "name": "Confirmation of receipt"},
        {"code": "T02", "name": "T02 Check confirmation of receipt"},
    ],
    "start_activities": ["Confirmation of receipt"],
    "end_activities": ["T02 Check confirmation of receipt"],
    "channels": ["Desk", "Post"],
    "departments": ["General"],
    "system_accounts": ["admin1"],
}

SPRAWY = "CaseID,Deadline,Department,Responsible,Channel\nS1,2022-01-01 10:00:00,General,U1,Desk\n"

ZDARZENIA = (
    "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
    "U1,S1,10,Confirmation of receipt,2022-01-02 10:00:00,Group 1\n"
    "U1,S1,11,T02 Check confirmation of receipt,2022-01-02 10:05:00,EMPTY\n"
)


@pytest.fixture
def sample_dir():
    return SAMPLE_DIR


@pytest.fixture
def opis_data():
    return copy.deepcopy(OPIS)


@pytest.fixture
def make_set(tmp_path):
    def make(opis=None, sprawy=SPRAWY, zdarzenia=ZDARZENIA):
        (tmp_path / "opis.json").write_text(
            json.dumps(OPIS if opis is None else opis, ensure_ascii=False), encoding="utf-8"
        )
        (tmp_path / "sprawy.csv").write_text(sprawy, encoding="utf-8")
        (tmp_path / "zdarzenia.csv").write_text(zdarzenia, encoding="utf-8")
        return tmp_path

    return make
