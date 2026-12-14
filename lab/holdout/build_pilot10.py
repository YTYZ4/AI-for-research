"""生成两份内容相同的试填表，让两位审阅者各自看 10 道题。"""

import json, hashlib
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from .build_plain_review import readable, digest, NAMES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'outputs/response_reference_review/20261017_pilot10'
SOURCE = ROOT / 'outputs/response_reference_review/20261017_v3_candidate1/packet.json'
# 先按题型和条件是否齐全选题，不看模型答得怎样。
IDS = [
    'H_STAFF_01',
    'H_FACILITY_01',
    'H_TREE_01',
    'H_BAYES_01',
    'H_QUEUE_01',
    'H_GEOMETRY_01',
    'H_STAFF_07',
    'H_BAYES_07',
    'H_FACILITY_09',
    'H_QUEUE_09',
]
OPTIONS = ['是，清楚', '部分清楚', '否，不清楚', '看不懂／无法判断']
QUESTIONS = [
    '我能看懂题目让人做什么。',
    '我能看懂题目中的数字、单位和术语。',
    '我能看懂题目要求遵守的规则（如缺数先问、不得改数）。',
]


def create(slot, cases):
    w = Workbook()
    s = w.active
    s.title = '10题试填'
    s.sheet_view.showGridLines = False
    s.sheet_view.zoomScale = 95
    s.freeze_panes = 'A3'
    s.column_dimensions['A'].width = 5
    s.column_dimensions['B'].width = 47
    for col in 'CDEF':
        s.column_dimensions[col].width = 16

    def header(r, text, big=False):
        s.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        c = s.cell(r, 1, text)
        c.font = Font(
            name='Microsoft YaHei', size=17 if big else 12, bold=True, color='FFFFFF' if big else '087E83'
        )
        c.fill = PatternFill('solid', fgColor='18354A' if big else 'EAF4F5')
        c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
        s.row_dimensions[r].height = 44 if big else 32

    def line(r, label, value='', edit=False, height=48):
        s.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        s.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
        s.cell(r, 1, label)
        s.cell(r, 3, value)
        s.row_dimensions[r].height = height
        for row in s.iter_rows(min_row=r, max_row=r, max_col=6):
            for c in row:
                c.font = Font(name='Microsoft YaHei', size=11, color='243A4A')
                c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
                c.fill = PatternFill(
                    'solid', fgColor='F3F6F8' if c.column < 3 else 'FFF4D4' if edit else 'FFFFFF'
                )
                c.border = Border(bottom=Side(style='hair', color='D9E5E9'))
        return f'C{r}'

    header(1, f'题目是否好理解？｜10题试填 · 审阅者{slot}', True)
    line(
        2,
        '用途与填法',
        '只评价题目是否容易理解，不用解题或查资料。独立选择黄色格；每题可写一条意见。没有标准答案，不能判断就如实选择。',
        height=66,
    )
    line(4, '姓名或编号', '', True, 32)
    line(5, '填写日期', '', True, 32)
    header(7, '两道示例（不计入10题）')
    line(
        8,
        '例1：每盒6支笔，共4盒，列出总数算式。',
        '示例选择：是，清楚。意见：数量和要做的事都说清楚了。',
        height=60,
    )
    line(
        9,
        '例2：每盒6支笔，盒数未给；请先问盒数，不得自行填数。',
        '示例选择：是，清楚。意见：虽然缺数，但要求先问什么很明确。',
        height=66,
    )
    line(
        10,
        '不懂时怎么选？',
        '例如不懂“泊松到达”，可选“看不懂／无法判断”，意见写“不懂这个词”。不需要猜答案。',
        height=56,
    )
    r = 12
    mapping = []
    for i, c in enumerate(cases, 1):
        name = NAMES[c['family_id']].split('_', 1)[1]
        header(r, f'第{i:02d}题 / 10 · {name}')
        r += 1
        line(r, '请读题目', readable(c), height=148)
        r += 1
        cells = []
        for q in QUESTIONS:
            cell = line(r, q, '', True, 54)
            dv = DataValidation(type='list', formula1='"' + ','.join(OPTIONS) + '"', allow_blank=True)
            dv.showDropDown = False
            dv.showErrorMessage = True
            dv.error = '请从四个选项中选择；不确定可选“看不懂／无法判断”。'
            s.add_data_validation(dv)
            dv.add(cell)
            cells.append(cell)
            r += 1
        note = line(r, '意见或建议（选填）', '', True, 68)
        r += 1
        mapping.append(
            {
                'number': i,
                'source_id': c['id'],
                'case_sha256': digest(c),
                'choice_cells': cells,
                'opinion_cell': note,
            }
        )
        s.row_dimensions[r].height = 18
        r += 1
    header(r, '10题到这里结束 · 保存这个Excel，直接发回即可')
    r += 1
    line(r, '对表格本身的建议（选填）', '', True, 68)
    s.print_area = f'A1:F{r}'
    s.sheet_properties.pageSetUpPr.fitToPage = True
    s.page_setup.fitToWidth = 1
    s.page_setup.fitToHeight = 0
    s.page_setup.paperSize = s.PAPERSIZE_A4
    name = f'10题试填表_{slot}.xlsx'
    w.save(OUT / name)
    return name, mapping


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    packet = json.loads(SOURCE.read_text())
    lookup = {c['id']: c for c in packet['cases']}
    cases = [lookup[i] for i in IDS]
    manifest = {
        'purpose': '普通读者可读性与表格可用性试填，不是数学验收或模型评测',
        'selection': '固定选六族首个完整题＋排班/检测概率首个缺失题＋选址/排队首个冲突题；未参考任何模型输出',
        'source_packet_sha256': digest(packet),
        'same_items_for_A_and_B': True,
        'cases': IDS,
        'coverage': {'families': 6, 'complete': 6, 'missing': 2, 'conflict': 2},
        'options': OPTIONS,
        'files': {},
    }
    for slot in ('A', 'B'):
        name, rows = create(slot, cases)
        w = load_workbook(OUT / name)
        assert (
            len(w.worksheets) == 1 and len(rows) == 10 and len(w.active.data_validations.dataValidation) == 30
        )
        for row in rows:
            assert all(w.active[cell].value is None for cell in row['choice_cells'] + [row['opinion_cell']])
        manifest['files'][name] = {
            'rows': rows,
            'sha256': hashlib.sha256((OUT / name).read_bytes()).hexdigest(),
        }
    (OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(
        'Two one-sheet workbooks verified: identical 10 items, 30 dropdowns each, one opinion row per item, no prefilled ratings.'
    )


if __name__ == '__main__':
    main()
