"""Score new chart-only question inferences with the same cached MiniLM as the previous experiment."""
import csv
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
PREVIOUS=REPO/'experiments/E011-question-similarity'
os.environ['HF_HOME']=str(PREVIOUS/'.cache/huggingface')
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import numpy as np
from sentence_transformers import SentenceTransformer

rows=json.loads((HERE/'reverse_pairs.json').read_text())
snapshot=json.loads((PREVIOUS/'model_snapshot.json').read_text())
model=SentenceTransformer(snapshot['snapshot_path'],device='cpu',local_files_only=True,trust_remote_code=False)
texts=list(dict.fromkeys(t for r in rows for t in [r['original_question_full'],r['original_analytical_question'],r['inferred_question']]))
vectors=model.encode(texts,normalize_embeddings=True,show_progress_bar=False,convert_to_numpy=True,batch_size=16)
if not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors,axis=1),1,atol=1e-5):
    raise ValueError('Invalid embeddings.')
if max(len(model.tokenizer.encode(t)) for t in texts)>model.max_seq_length:
    raise ValueError('Text truncation would occur.')
lookup=dict(zip(texts,vectors))
for row in rows:
    inferred=lookup[row['inferred_question']]
    row['cosine_similarity_analytical']=float(np.clip(lookup[row['original_analytical_question']]@inferred,-1,1))
    row['cosine_distance_analytical']=1-row['cosine_similarity_analytical']
    row['cosine_similarity_full_input']=float(np.clip(lookup[row['original_question_full']]@inferred,-1,1))
    row['cosine_distance_full_input']=1-row['cosine_similarity_full_input']
with (HERE/'roundtrip_similarity.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
(HERE/'roundtrip_similarity.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
np.savez_compressed(HERE/'embeddings.npz',texts=np.asarray(texts),embeddings=vectors)
status=json.loads((HERE/'generation_status.json').read_text())
meta={'model':snapshot['model'],'revision':snapshot['revision'],'normalized_embeddings':True,
      'embedding_dimension':vectors.shape[1],'device':'cpu','n_selected_charts':len(rows),
      'n_original_questions':len({r['question_id'] for r in rows}),
      'pairs_sha256':hashlib.sha256((HERE/'reverse_pairs.json').read_bytes()).hexdigest(),
      'packages':{p:importlib.metadata.version(p) for p in ['sentence-transformers','transformers','torch','numpy']}}
(HERE/'similarity_metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
lines=['# E011 generalisation: clear questions and chart-only reverse inference','',
       f"{status['completed']}/{status['attempted']} generation runs completed; {status['n_options']} chart options generated. "
       f"{len(rows)} maximum-probability charts selected across {meta['n_original_questions']} questions (exact ties retained).",'',
       'Generator: frozen E010-v4 / GPT-6 Luna, one repeat per question, 50 steps. Data matches the pinned team fingerprint. '
       'Original questions and generator explanations were hidden during image-only inference. '
       'MiniLM scoring was offline, with the same model snapshot as the previous similarity experiment.','',
       '| Question | Option | Probability | Cosine similarity: analytical question | Cosine similarity: full input |',
       '|---|---:|---:|---:|---:|']
for r in rows:
    lines.append(f"| {r['question_id']} | {r['option_id']} | {r['probability']:.4f} | {r['cosine_similarity_analytical']:.4f} | {r['cosine_similarity_full_input']:.4f} |")
lines+=['','## Original and inferred questions','','| Question / option | Original analytical question | Question inferred from the image |','|---|---|---|']
for r in rows:
    lines.append(f"| {r['question_id']} / {r['option_id']} | {r['original_analytical_question']} | {r['inferred_question']} |")
lines+=['','## Limits','',
        '- This is the requested chart-only condition. Titles and captions remain visible; it is not the values-only T3 test.',
        '- The same model family generated and read the charts, in separate contexts.',
        '- One generation repeat per question; top-probability ties create dependent rows.',
        '- Cosine similarity is not correctness, alignment probability, or a substitute for checking metrics and denominators.',
        '- No new grading standard or g8.3 error-rate estimate was produced. Independent SQL validated answerability, not all generated numbers.','']
(HERE/'REPORT.md').write_text('\n'.join(lines))
for r in rows:
    print(f"{r['question_id']} option {r['option_id']}: cosine={r['cosine_similarity_analytical']:.4f}")
print('Saved:',HERE/'roundtrip_similarity.csv')
