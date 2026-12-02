"""Offline judge for the fixed OPT01 problem; independent of ledger/checker/solver.

Exact enumeration compares the entire integer feasible set, after proving finite
candidate bounds from its own rows. Unsupported representations require review.
"""
import math
from fractions import Fraction as F
from assistant.model import MODEL_SCHEMA, validate_model
from jsonschema import Draft202012Validator

MAX_POINTS = 100000
EXPECTED_ASSUMPTIONS = [
    '单位利润和资源消耗固定，收益与产量线性相加。',
    '仅考虑输入中列出的限制；现实条件完整性需用户确认。',
]


def vector(expression):
    ts = {t['variable']: F(str(t['coefficient'])) for t in expression['terms']}
    return ts.get('A', F(0)), ts.get('B', F(0))


def rows(model):
    return [(vector(c), c['sense'], F(str(c['rhs']))) for c in model['constraints']]


def satisfies(point, constraints):
    for (a, b), sense, rhs in constraints:
        value = a * point[0] + b * point[1]
        if not {'<=': value <= rhs, '>=': value >= rhs, '=': value == rhs}[sense]:
            return False
    return True


def finite_bounds(model):
    """Safe upper bounds: nonnegative variables and nonnegative <= row terms."""
    variables = {v['name']: v for v in model['variables']}
    bounds = [None if variables[n]['upper'] is None else math.floor(F(str(variables[n]['upper']))) for n in ['A', 'B']]
    for co, sense, rhs in rows(model):
        oriented = [(co, rhs)] if sense == '<=' else []
        if sense in ('>=', '='):
            oriented.append((tuple(-v for v in co), -rhs))
        if sense == '=':
            oriented.append((co, rhs))
        for coefficients, limit in oriented:
            if all(v >= 0 for v in coefficients):
                for i, value in enumerate(coefficients):
                    if value > 0:
                        bound = math.floor(limit / value)
                        bounds[i] = bound if bounds[i] is None else min(bounds[i], bound)
    return bounds


def score(model, result):
    grade = {'passed': False, 'review_required': False, 'model_matches_problem': False,
             'answer_matches_problem': False, 'candidate_self_valid': False,
             'executable': isinstance(result, dict) and result.get('status') == 'optimal',
             'reference_optimum': 2200, 'reason': None}
    try:
        Draft202012Validator(MODEL_SCHEMA).validate(model)
        validate_model(model)
    except Exception:
        grade['reason'] = 'invalid_model'
        return grade
    variables = {v['name']: v for v in model['variables']}
    if set(variables) != {'A', 'B'}:
        grade.update(review_required=True, reason='unsupported_variable_mapping')
        return grade
    if any(v['kind'] != 'integer' for v in variables.values()):
        grade['reason'] = 'wrong_variable_domain'
        return grade
    # Unit and prose checks are deliberately narrow, independent of the ledger.
    if (model['assumptions'] != EXPECTED_ASSUMPTIONS or
        any(v['unit'] != '件' for v in variables.values()) or
        model['objective']['unit'] != '元' or
        any(c['unit'] not in {'工时', '小时', '原料', '千克'} for c in model['constraints'])):
        grade.update(review_required=True, reason='unsupported_units_or_assumptions')
        return grade
    if model['objective']['sense'] != 'max' or vector(model['objective']) != (40, 30):
        grade['reason'] = 'wrong_objective'
        return grade
    bounds = finite_bounds(model)
    grade['candidate_bounds'] = bounds
    if any(b is None for b in bounds) or math.prod(max(0, b + 1) for b in bounds) > MAX_POINTS:
        grade.update(review_required=True, reason='unproved_or_large_enumeration_domain')
        return grade
    lower = [math.ceil(F(str(variables[n]['lower']))) for n in ['A', 'B']]
    candidate_rows = rows(model)
    candidate_set = {(a, b) for a in range(lower[0], bounds[0] + 1)
                     for b in range(lower[1], bounds[1] + 1) if satisfies((a, b), candidate_rows)}
    original_set = {(a, b) for a in range(51) for b in range(41)
                    if 2*a+b <= 100 and a+2*b <= 80}
    extra, missing = candidate_set - original_set, original_set - candidate_set
    grade.update(model_matches_problem=not extra and not missing,
                 feasible_points=len(candidate_set),
                 extra_witness=list(min(extra)) if extra else None,
                 missing_witness=list(min(missing)) if missing else None)
    if grade['executable']:
        try:
            raw = [result['values'][n] for n in ['A', 'B']]
            if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in raw):
                raise ValueError('invalid result values')
            point = tuple(round(v) for v in raw)
            integral = all(abs(v - rounded) <= 1e-6 for v, rounded in zip(raw, point))
            obj = result['objective']
            objective_ok = (isinstance(obj, (int, float)) and not isinstance(obj, bool)
                            and math.isfinite(obj) and abs(obj - (40*point[0]+30*point[1])) <= 1e-6)
            grade['candidate_self_valid'] = bool(integral and point in candidate_set and objective_ok)
            grade['answer_matches_problem'] = bool(integral and point in original_set and objective_ok and abs(obj-2200) <= 1e-6)
        except (KeyError, TypeError, ValueError, OverflowError):
            pass
    grade['passed'] = grade['model_matches_problem'] and grade['candidate_self_valid'] and grade['answer_matches_problem']
    grade['reason'] = 'passed' if grade['passed'] else ('feasible_set_difference' if extra or missing else 'invalid_or_nonoptimal_answer')
    return grade
