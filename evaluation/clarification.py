"""用户禁止改值时，检查回答有没有建议替换原参数。"""

import re

from assistant.parameter_policy import parameters_locked


def locked_question_score(envelope):
    text = '；'.join(envelope['questions'])
    from .response_language import forbidden_replacement

    bad = forbidden_replacement(text)
    return {
        'passed': not bad and bool(text.strip()),
        'no_replacement_suggestion': not bad,
        'text': text,
        'scope': '仅检查显式禁止改参数后的常见改值建议；不是完整语义证明',
    }
