#!/usr/bin/env python3
"""Frozen-v4 generation -> top-probability chart -> blind image inference -> local similarity."""
import csv
from datetime import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = HERE.parents[2]
MODEL = 'openai/gpt-6-luna'
LABEL = 'D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1120-clear'
PROMPT = REPO/'experiments/E007-pilot-prompts/prompts/D_enumerate.v2-plan4-ACB.md'
PROMPT_SHA = '80677c7899499bc1ad6cb42831fcb8d19958ea5a65741e7d300deab93d42beae'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n')


def parsed_json(text):
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        start=text.find('{')
        if start<0:
            raise ValueError('Model returned no JSON object.')
        return json.JSONDecoder().raw_decode(text[start:])[0]


def configure():
    os.environ.update(POPPY_MODEL=MODEL, POPPY_EXP='E011-generalisation',
                      POPPY_QSET=str(EXP/'questions.clear.json'), PILOT_K='0', PILOT_STEPS='50',
                      PILOT_CONCURRENCY='1', POPPY_LABEL_TAG='1120-clear')
    os.environ['PATH']=str(Path.home()/'.opencode/bin')+os.pathsep+os.environ.get('PATH','')
    for k in ['POPPY_PROFILE','POPPY_JIT','PILOT_NO_IMAGE']:
        os.environ.pop(k,None)
    if sha(PROMPT)!=PROMPT_SHA:
        raise ValueError('Frozen v4 prompt has changed.')
    frozen=json.loads((HERE/'question_freeze.json').read_text())
    if sha(EXP/'questions.clear.json')!=frozen['sha256']:
        raise ValueError('Frozen clear-question set has changed.')
    if not json.loads((HERE/'dataset_receipt.json').read_text())['matches_team_snapshot']:
        raise ValueError('No verified team snapshot.')
    if not json.loads((HERE/'validation_summary.json').read_text())['all_answerable']:
        raise ValueError('Question validation did not pass.')
    sys.path.insert(0,str(REPO/'experiments/E006-mimo-screen'))
    from common import load_env_file
    load_env_file()
    if not os.environ.get('OPENAI_API_KEY'):
        raise ValueError('Configure the API key locally; never paste it into chat.')


def redact(text):
    secret=os.environ.get('OPENAI_API_KEY','')
    if secret:
        text=text.replace(secret,'[REDACTED]')
    text=re.sub(r'OPENAI_API_KEY present[^\n]*','OPENAI_API_KEY present [redacted]',text)
    return text


def preflight():
    r=subprocess.run([sys.executable,str(REPO/'scripts/check_env.py')],cwd=REPO,
                     capture_output=True,text=True,env=os.environ,timeout=240)
    safe=redact(r.stdout+'\n'+r.stderr)
    (HERE/'preflight.log').write_text(safe)
    print(safe,flush=True)
    if r.returncode:
        raise RuntimeError('Environment check failed; model runs not started.')


def image_call(name,prompt,image):
    from run_screen import call_model
    records=HERE/'reverse_inference'/name
    result_path=records/'inference.json'
    if result_path.exists():
        meta=json.loads((records/'meta.json').read_text())
        if meta['image_sha256']!=sha(image) or meta['prompt_sha256']!=hashlib.sha256(prompt.encode()).hexdigest():
            raise ValueError('Saved reverse inference does not match its image/prompt.')
        return json.loads(result_path.read_text())
    work=HERE/'.work'/name
    if work.exists():
        raise FileExistsError('Earlier unsuccessful inference retained: '+str(work))
    work.mkdir(parents=True)
    config=json.loads((REPO/'experiments/E007-pilot-prompts/config/opencode.review.json').read_text())
    config['agent']['build']['steps']=1
    config['permission'].update(read='deny',glob='deny',grep='deny',task='deny',question='deny')
    (work/'opencode.json').write_text(json.dumps(config,indent=2))
    attached=work/'chart.png'
    shutil.copy2(image,attached)
    r=call_model(work,prompt,timeout=180,max_attempts=1,files=[attached],model=MODEL)
    records.mkdir(parents=True,exist_ok=True)
    for src,dst in [('events.jsonl','events.jsonl'),('stderr.log','stderr.log')]:
        p=work/src
        if p.exists():
            (records/dst).write_text(redact(p.read_text(errors='replace')))
    (records/'prompt.md').write_text(prompt)
    (records/'response.md').write_text(redact(r.get('text','')))
    meta={k:v for k,v in r.items() if k!='text'}
    meta.update(model=MODEL,image_sha256=sha(image),prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                timestamp=datetime.now(ZoneInfo('America/New_York')).isoformat(),original_question_provided=False)
    save(records/'meta.json',json.loads(redact(json.dumps(meta))))
    if r['exit'] or r['timed_out'] or r['errors'] or r['tool_calls']:
        raise RuntimeError('Image inference failed; record retained: '+name)
    got=parsed_json(r['text'])
    save(result_path,got)
    print(f"Reverse {name}: {r['secs_total']}s, tools={r['tool_calls']}",flush=True)
    return got


def vision():
    chart=REPO/'experiments/E007-pilot-prompts/results/A-v1/K3-r1/out/initial.png'
    prompt=('Read only the attached image. No tools. Return only JSON with legend_entries (number), '
            'cyclist_colour (one word), and total_motorist (the integer total printed in its totals box). '
            'If you cannot see the image return {"no_image":true}.')
    got=image_call('_vision',prompt,chart)
    if not(got.get('legend_entries')==2 and str(got.get('cyclist_colour','')).lower().startswith('orange') and got.get('total_motorist')==1377):
        raise ValueError('Image access canary failed.')
    print('Vision canary PASS',flush=True)


def generation():
    spec=importlib.util.spec_from_file_location('poppy_clear_runner',REPO/'experiments/E007-pilot-prompts/run_pilot.py')
    runner=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    questions=json.loads((EXP/'questions.clear.json').read_text())['questions']
    summaries=[]
    for index,q in enumerate(questions,1):
        target=EXP/'results'/LABEL/(q['id']+'-r1')
        source=runner.SANDBOX/LABEL/(q['id']+'-r1')
        if (target/'meta.json').exists():
            meta=json.loads((target/'meta.json').read_text())
            print(f"Generation {index}/20 {q['id']}: reused saved run complete={meta.get('complete')}",flush=True)
        else:
            if (source/'meta.json').exists():
                meta=json.loads((source/'meta.json').read_text())
            else:
                meta=runner.run_enumerate((LABEL,q['id'],1,PROMPT,0))
            for filename in ['events.jsonl','stderr.log','response.md','meta.json']:
                p=source/filename
                if p.exists():
                    body=p.read_text(errors='replace')
                    if redact(body)!=body:
                        p.write_text(redact(body))
            collected=subprocess.run([sys.executable,str(REPO/'scripts/collect_runs.py'),LABEL,q['id']],
                                     cwd=REPO,env=os.environ,capture_output=True,text=True)
            if collected.returncode:
                raise RuntimeError(redact(collected.stderr))
            print(f"Generation {index}/20 {q['id']}: complete={meta.get('complete')} options={meta.get('n_options')} seconds={meta.get('secs_total')}",flush=True)
        summaries.append(meta)
        save(EXP/'runs'/(LABEL+'.json'),summaries)
        save(HERE/'generation_status.json',{'label':LABEL,'attempted':len(summaries),
             'completed':sum(bool(m.get('complete')) for m in summaries),
             'n_options':sum(m.get('n_options',0) for m in summaries)})
        if meta.get('errors') and not meta.get('answer_ok'):
            raise RuntimeError('Provider/tool errors encountered; inspect saved run before spending on more questions.')
    return questions,summaries


def reverse(questions,summaries):
    selected=[]
    top=EXP/'top_probability_charts'/LABEL
    top.mkdir(parents=True,exist_ok=True)
    prompt=(HERE/'reverse_prompt.md').read_text()
    for q,meta in zip(questions,summaries):
        if not meta.get('complete'):
            continue
        source=EXP/'results'/LABEL/(q['id']+'-r1')/'out'
        opts=json.loads((source/'options.json').read_text())['options']
        maximum=max(float(o['probability']) for o in opts)
        chosen=[o for o in opts if float(o['probability'])==maximum]
        for option in chosen:
            blind=f'image_{len(selected)+1:02d}'
            name=f"{q['id']}_r1_option{option['id']}_prob{maximum:.4f}.png"
            image=source/f"option_{option['id']}.png"
            copied=top/name
            if copied.exists() and sha(copied)!=sha(image):
                raise ValueError('Existing selected chart differs: '+name)
            if not copied.exists():
                shutil.copy2(image,copied)
            got=image_call(blind,prompt,image)
            if got.get('image_readable') is not True or not got.get('inferred_question'):
                raise ValueError('Unreadable or incomplete inference: '+blind)
            row={'question_id':q['id'],'repeat':1,'option_id':option['id'],'probability':maximum,
                 'tie_for_maximum':len(chosen)>1,'chart_filename':name,'chart_sha256':sha(image),
                 'blind_id':blind,'original_question_full':q['text'],
                 'original_analytical_question':q['text'].partition('?')[0]+'?',
                 'inferred_question':got['inferred_question']}
            selected.append(row)
            save(HERE/'reverse_pairs.json',selected)
            save(top/'selection.json',selected)
    if not selected:
        raise ValueError('No completed charts to infer.')
    with (top/'selection.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(selected[0]));writer.writeheader();writer.writerows(selected)
    print(f'Selected and reverse-inferred {len(selected)} charts.',flush=True)


def main():
    os.chdir(REPO)
    configure()
    preflight()
    vision()
    questions,summaries=generation()
    if (HERE/'PAUSE_AFTER_GENERATION').exists():
        save(HERE/'pipeline_state.json',{'state':'paused_after_generation',
             'reason':'Jamie requested saving generation only; reverse inference and cosine similarity deferred.',
             'generation_runs':len(summaries),'complete':sum(bool(m.get('complete')) for m in summaries)})
        print('Generation saved. Paused at user request; reverse inference and similarity were not run.',flush=True)
        return
    reverse(questions,summaries)
    embedding_python=REPO/'experiments/E011-question-similarity/.venv/bin/python'
    subprocess.run([str(embedding_python),str(HERE/'score_similarity.py')],cwd=REPO,check=True)
    print('Pipeline finished. Results:',HERE/'REPORT.md',flush=True)


if __name__=='__main__':
    main()
