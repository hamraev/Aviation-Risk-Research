import json
from pathlib import Path

import pytest

from scripts.utilities.check_source_registry import FIELDS, check_registry


def test_registry_schema_and_all_candidates():
    entries = json.loads(Path('docs/source_registry.json').read_text())
    assert check_registry(entries) >= 12
    assert len({e['dataset_name'] for e in entries}) == len(entries)


def test_unverified_source_cannot_claim_download_without_file():
    entry = dict.fromkeys(FIELDS)
    entry.update(dataset_id='test', status='downloaded')
    with pytest.raises(ValueError):
        check_registry([entry])
    entry['status'] = 'invented_status'
    with pytest.raises(ValueError):
        check_registry([entry])
