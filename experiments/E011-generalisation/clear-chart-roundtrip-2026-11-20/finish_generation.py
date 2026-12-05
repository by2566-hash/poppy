"""Index and verify saved generation artifacts only; no model, selection, inference or similarity calls."""
import csv
import hashlib
import json
from pathlib import Path
from PIL import Image

HERE=Path(__file__).resolve().parent
EXP=HERE.parent
REPO=HERE.parents[2]
LABEL='D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1120-clear'
questions=json.loads((EXP/'questions.clear.json').read_text())['questions']
rows=[]
per_question=[]
for q in questions:
    folder=EXP/'results'/LABEL/(q['id']+'-r1')
    meta=json.loads((folder/'meta.json').read_text())
    if meta.get('question')!=q['text']:
        raise ValueError('Input question changed: '+q['id'])
    opts=json.loads((folder/'out/options.json').read_text())['options']
    per_question.append({'question_id':q['id'],'complete':meta['complete'],'n_options':len(opts),
                         'secs_total':meta.get('secs_total'),'steps':meta.get('steps')})
    for o in opts:
        image=folder/'out'/f"option_{o['id']}.png"
        values=folder/'out'/f"values_{o['id']}.csv"
        if not image.is_file() or not values.is_file():
            raise FileNotFoundError(f"Missing image/values for {q['id']} option {o['id']}")
        with Image.open(image) as check:
            check.verify()
        rows.append({'question_id':q['id'],'repeat':1,'option_id':o['id'],
                     'probability':o['probability'],'original_question':q['text'],
                     'metric':o['metric'],'denominator':o['denominator'],'grouping':o['grouping'],
                     'chart_type':o['chart_type'],'reason':o['reason'],'answer':o['answer'],
                     'interpretation':o.get('interpretation',''),
                     'chart_path':str(image.relative_to(REPO)),'values_path':str(values.relative_to(REPO)),
                     'chart_sha256':hashlib.sha256(image.read_bytes()).hexdigest(),
                     'plan_saved':(folder/'out'/f"plan_{o['id']}.json").is_file(),
                     'check_saved':(folder/'out'/f"check_{o['id']}.csv").is_file()})
with (HERE/'generation_manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
(HERE/'generation_manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
inference_records=[p for p in (HERE/'reverse_inference').glob('image_*') if p.is_dir()]
if inference_records:
    raise ValueError('Unexpected reverse-inference records; inspect before reporting a clean pause.')
state={'state':'paused_after_generation','user_instruction':'Finish and save charts only; no inverse inference yet.',
       'label':LABEL,'n_questions':len(questions),'n_complete':sum(r['complete'] for r in per_question),
       'n_options':len(rows),'n_verified_pngs':len(rows),'n_chart_reverse_inference_calls':0,
       'cosine_similarity_computed':False,'runs':per_question}
(HERE/'pipeline_state.json').write_text(json.dumps(state,indent=2)+'\n')
lines=['# E011: clear-question chart generation — paused before reverse inference','',
       f"{state['n_complete']}/{len(questions)} runs completed, with {len(rows)} saved chart options. Every PNG opens successfully and has a plotted-values CSV.",'',
       'Generator: GPT-6 Luna; frozen E010-v4; one run per question, free number of options, 50-step cap. '
       'The team data fingerprint and environment checks passed. Independent SQL answers were saved before generation.', '',
       '**Paused at Jamie\'s request. No reverse inference on these charts and no cosine similarity were performed.** '
       'The separate image-access canary is a preflight only.','',
       '| Question | Completed | Chart options | Steps | Seconds |','|---|---|---:|---:|---:|']
for r in per_question:
    lines.append(f"| {r['question_id']} | {r['complete']} | {r['n_options']} | {r['steps']} | {r['secs_total']} |")
lines+=['','## Output files','',
        '- All run outputs: `../results/'+LABEL+'/` (one folder per question).',
        '- Input questions: `../clear_questions.md`, `../questions.clear.json`.',
        '- `generation_manifest.csv` / `.json`: each chart with its probability, reason, conclusion, explanation and source path.',
        '- `pipeline_state.json`: machine-readable saved counts and pause state.','',
        'Completion and PNG verification are artifact checks; they do not establish numerical correctness or visualization quality. '
        'Reference SQL validates answerability, not every model-generated calculation.','']
(HERE/'GENERATION_REPORT.md').write_text('\n'.join(lines))
print(json.dumps({k:v for k,v in state.items() if k!='runs'},indent=2))
print('Report:',HERE/'GENERATION_REPORT.md')
