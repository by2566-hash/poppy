#!/usr/bin/env python3
"""Download one public embedding snapshot; do not read repo credentials."""
import os
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
os.environ['HF_HOME'] = str(HERE/'.cache/huggingface')
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
os.environ['HF_HUB_DISABLE_XET'] = '1'
from huggingface_hub import snapshot_download

MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
snapshot = Path(snapshot_download(repo_id=MODEL, allow_patterns=[
    'modules.json', 'config_sentence_transformers.json', 'config.json', 'sentence_bert_config.json',
    'tokenizer.json', 'tokenizer_config.json', 'special_tokens_map.json', 'vocab.txt',
    'model.safetensors', '1_Pooling/config.json', '2_Normalize/config.json',
], token=False))
record = {'model': MODEL, 'revision': snapshot.name, 'snapshot_path': str(snapshot)}
(HERE/'model_snapshot.json').write_text(json.dumps(record, indent=2)+'\n')
print('Downloaded:', MODEL)
print('Revision:', snapshot.name)
