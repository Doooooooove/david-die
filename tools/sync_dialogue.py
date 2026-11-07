"""把剧情编辑/剧情与对白.md 中的人工对白同步到 Godot 剧情数据。"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / '剧情编辑/剧情与对白.md'
STORY = ROOT / 'source/story.gd'

def section(text, heading):
    match = re.search(r'^## ' + re.escape(heading) + r'\s*\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not match:
        raise ValueError('缺少章节：' + heading)
    return match.group(1).strip()

def paragraphs(text):
    return [p.strip() for p in re.split(r'\n\s*\n', text.strip()) if p.strip() and not p.strip().startswith('【剧情说明】')]

def literal(value):
    return json.dumps(value, ensure_ascii=False, indent='\t')

def main():
    draft = DRAFT.read_text()
    story = STORY.read_text()
    start = story.index('const BOSSES = ')
    end = story.index('const PHASE_LINES = ')
    boss_data = story[start:end].split(' = ', 1)[1].strip()
    # Hospital and parcel text are written between BOSSES and PHASE_LINES after the first sync.
    boss_data = boss_data.split('\nconst ', 1)[0].strip()
    bosses = json.loads(boss_data)
    for boss in bosses:
        part = section(draft, boss['name'])
        before, after = part.split('战后：', 1)
        boss['intro'] = paragraphs(before.split('战前：', 1)[1])
        boss['outro'] = paragraphs(after)
        if not boss['intro'] or not boss['outro']:
            raise ValueError('对白为空：' + boss['name'])
    hospital = section(draft, '医院')
    visit, result = hospital.split('检查后：', 1)
    visit = paragraphs(visit.split('问诊：', 1)[1])
    result = paragraphs(result)
    letter = '\n\n'.join(paragraphs(section(draft, '最后的生日信（原文）')))
    parcel = paragraphs(section(draft, '香水开箱画面中的文字'))
    if len(parcel) < 4:
        raise ValueError('开箱文字至少需要标题、面单、签收文字、祝福四段')
    parcel_data = dict(title=parcel[0], recipient=parcel[1], gift='\n'.join(parcel[2:-2]), received=parcel[-2], wish=parcel[-1])
    new = 'const BOSSES = ' + literal(bosses) + '\n'
    new += 'const HOSPITAL_VISIT = ' + literal(visit) + '\n'
    new += 'const HOSPITAL_RESULT = ' + literal(result) + '\n'
    new += 'const PARCEL_TEXT = ' + literal(parcel_data) + '\n'
    story = story[:start] + new + story[end:]
    story = story[:story.index('const LETTER = ')] + 'const LETTER = ' + json.dumps(letter, ensure_ascii=False) + '\n'
    STORY.write_text(story)
    print('已同步：四位 Boss、医院、生日信、开箱文字')
    print(' / '.join(b['name'] + ' ' + str(len(b['intro'])) + '+' + str(len(b['outro'])) + '句' for b in bosses))

if __name__ == '__main__':
    main()
