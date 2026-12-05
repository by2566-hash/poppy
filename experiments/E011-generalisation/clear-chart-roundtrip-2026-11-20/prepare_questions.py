"""Save twenty explicit, answerable held-out questions without changing the frozen agent prompt."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
ENDING = ' Make a chart and answer based on this crash data.'
QUESTIONS = [
    'For NYC police-reported crashes dated 2013 to 2025, how many crash records fall in each calendar month, pooling the same month across years?',
    'How many NYC police-reported crashes involved at least one person killed in each year from 2013 to 2025?',
    'How many NYC police-reported crashes involved at least one person injured in each year from 2013 to 2025?',
    'Among NYC police-reported crashes dated 2013 to 2025 with a nonmissing number of persons injured, how many records report zero, exactly one, exactly two, or three or more people injured?',
    'Across NYC police-reported crashes dated 2013 to 2025, what percentage of crashes involved at least one person injured for each day of the week, using all reported crashes on that weekday as the denominator?',
    'How many NYC police-reported crashes with at least one cyclist injured occurred in each borough during 2013 to 2025, with records having a missing or blank borough shown as a separate Unknown group?',
    'During 2013 to 2025, what percentage of NYC police-reported crashes in each borough involved at least one pedestrian injured, using all crashes in that borough as the denominator and showing missing or blank boroughs as Unknown?',
    'During 2013 to 2025, what percentage of NYC police-reported crashes in each borough involved at least one person killed, using all crashes in that borough as the denominator and showing missing or blank boroughs as Unknown?',
    'For each clock hour from 0 to 23, what percentage of NYC police-reported crashes with a recorded crash time involved at least one person killed during 2013 to 2025, using all crashes in that hour as the denominator?',
    'For NYC police-reported crashes dated 2013 to 2025 pooled by calendar month, what was the mean number of persons injured per crash, using only records with a nonmissing injury count?',
    'What were the ten most frequent recorded vehicle_type_code1 values in NYC police-reported crashes during 2013 to 2025, trimming whitespace and treating NULL or blank values as Unknown, with ties ordered alphabetically?',
    'What percentage of NYC police-reported crashes in each year from 2013 to 2025 have vehicle_type_code1 missing as NULL or blank after trimming whitespace, using all crashes in that year as the denominator?',
    'Among NYC police-reported crashes dated 2013 to 2025 whose first-vehicle contributing factor is Driver Inattention/Distraction after trimming whitespace and ignoring case, how many involved at least one person injured and how many reported zero persons injured, excluding missing injury counts?',
    'For each year from 2013 to 2025, what percentage of NYC police-reported crashes have the first-vehicle contributing factor equal to Unspecified after trimming whitespace and ignoring case, using all crashes in that year as the denominator?',
    'How many NYC police-reported crashes in each year from 2013 to 2025 list Alcohol Involvement in at least one of the five contributing-factor fields, matching after trimming whitespace and ignoring case and counting each crash only once?',
    'Which ten recorded ZIP codes had the largest number of NYC police-reported crashes involving at least one person injured during 2013 to 2025, considering only nonblank ZIP codes and breaking ties by ZIP code in ascending order?',
    'How many NYC police-reported crashes in each year from 2013 to 2025 have both latitude and longitude present, and how many have at least one coordinate NULL?',
    'For NYC police-reported crashes dated 2013 to 2025, what percentage of all injured persons were pedestrians in each borough, calculated as the sum of pedestrian injuries divided by the sum of persons injured, with missing or blank boroughs shown as Unknown?',
    'For NYC police-reported crashes dated 2013 to 2025 pooled by calendar month, how many crashes involved at least one pedestrian injured or killed, counting each crash only once?',
    'How many fatal NYC police-reported crashes dated 2013 to 2025 involved exactly one person killed, and how many involved two or more people killed?',
]


def main():
    items = [{'id': f'TC{i:02d}', 'base': f'TC{i:02d}', 'type': 'clear', 'text': text+ENDING}
             for i, text in enumerate(QUESTIONS, 1)]
    full_path = EXP/'questions.json'
    data = json.loads(full_path.read_text())
    old = {q['id']: q for q in data['questions']}
    for item in items:
        if item['id'] in old and old[item['id']] != item:
            raise ValueError('Question ID already holds a different question: '+item['id'])
        if any(q['text'].strip() == item['text'].strip() and q['id'] != item['id'] for q in data['questions']):
            raise ValueError('Duplicate question text: '+item['id'])
        if item['id'] not in old:
            data['questions'].append(item)
    data['version'] = 'generalisation-v2-clear-added'
    data['clear_added'] = '2026-11-20'
    data['purpose'] = 'Held-out questions: 20 clear TC01-TC20, 20 ambiguous TA01-TA20, 5 insufficient TI01-TI05. Clear questions specify metrics, denominators, grouping and complete-year windows.'
    full_path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')
    only = {'version': 'clear-heldout-2026-11-20', 'questions': items}
    clear_path = EXP/'questions.clear.json'
    clear_path.write_text(json.dumps(only, indent=2, ensure_ascii=False)+'\n')
    lines = ['# Twenty clear held-out questions', '',
             'All questions use the local NYC police-reported crash table and the complete years 2013–2025. '
             'This chart-only round-trip experiment runs the frozen E010-v4 once per question. '
             'The same frozen prompt is used without tuning on these questions.', '',
             '| ID | Input question |', '|---|---|']
    lines += [f"| {q['id']} | {q['text']} |" for q in items]
    (EXP/'clear_questions.md').write_text('\n'.join(lines)+'\n')
    digest = hashlib.sha256(clear_path.read_bytes()).hexdigest()
    freeze = HERE/'question_freeze.json'
    record = {'questions_file': str(clear_path.relative_to(REPO)), 'sha256': digest,
              'question_ids': [q['id'] for q in items], 'generator_prompt': 'D_enumerate.v2-plan4-ACB.md',
              'generator_repeats': 1, 'model': 'openai/gpt-6-luna', 'step_cap': 50,
              'selection': 'maximum probability per completed run; retain every exact tie',
              'reverse_condition': 'unchanged chart image only, fresh context, original question and output explanations withheld',
              'similarity_model': 'sentence-transformers/all-MiniLM-L6-v2'}
    if freeze.exists() and json.loads(freeze.read_text()) != record:
        raise ValueError('Question freeze already differs; preserve the earlier experiment.')
    freeze.write_text(json.dumps(record, indent=2)+'\n')
    print('Saved 20 clear questions; combined question set:', len(data['questions']))
    print('Clear set SHA256:', digest)
    print('Readable questions:', EXP/'clear_questions.md')


if __name__ == '__main__':
    main()
