"""Pure comparison against a trusted human-authored source ledger, not an NLP parser."""
import hashlib
from fractions import Fraction
from assistant.model import validate_model, MODEL_SCHEMA
from jsonschema import Draft202012Validator


def _vector(expression, names):
    terms = {t['variable']: Fraction(str(t['coefficient'])) for t in expression['terms']}
    return tuple(terms.get(n, Fraction(0)) for n in names)


def _constraint(expression, names):
    values = (*_vector(expression, names), Fraction(str(expression['rhs'])))
    factor = next((v for v in values if v), Fraction(1))
    sense = expression['sense']
    if factor < 0:
        sense = {'<=': '>=', '>=': '<=', '=': '='}[sense]
    return sense, tuple(v / factor for v in values)


def check_consistency(problem, ledger, candidate):
    """Return consistent/mismatch/unknown. Does not prove arbitrary model equivalence."""
    issues, unknown = [], []
    def result():
        return {'status': 'unknown' if unknown else ('mismatch' if issues else 'consistent'),
                'issues': issues, 'unknown_reasons': unknown,
                'scope': '人工原题条件表的直接线性表示契约；非自动题意理解或一般等价证明',
                'direct_corrections': 0}
    def issue(code, field, source):
        issues.append({'code': code, 'field': field, 'quotes': source['quotes'],
                       'detail': '候选与原题条件表不一致；请核对所引原文。'})
    try:
        if ledger['version'] != 'manual_production_v1':
            raise ValueError('unsupported ledger version')
        if ledger['problem_sha256'] != hashlib.sha256(problem.encode()).hexdigest():
            raise ValueError('problem hash mismatch')
        aliases = ledger['unit_aliases']
        stripped = {}
        for key in ['variables', 'constraints']:
            stripped[key] = []
            for entry in ledger[key]:
                if not entry['quotes'] or any(not isinstance(q, str) or not q or q not in problem for q in entry['quotes']):
                    raise ValueError('invalid source quotation')
                stripped[key].append({k: v for k, v in entry.items() if k != 'quotes'})
        objective = ledger['objective']
        if not objective['quotes'] or any(not isinstance(q, str) or not q or q not in problem for q in objective['quotes']):
            raise ValueError('invalid objective quotation')
        stripped['objective'] = {k: v for k, v in objective.items() if k != 'quotes'}
        for variable in stripped['variables']:
            variable['description'] = variable['name']
        expected = dict(name='source ledger', assumptions=ledger['allowed_assumptions'], **stripped)
        validate_model(expected)
        names = sorted(v['name'] for v in expected['variables'])
        source_units = [c['unit'] for c in expected['constraints']]
        if len(set(source_units)) != len(source_units):
            raise ValueError('resource units must uniquely identify rows in v1')
        for entry in [*expected['variables'], expected['objective'], *expected['constraints']]:
            if aliases.get(entry['unit']) != entry['unit']:
                raise ValueError('ledger units must be canonical')
        if any(not isinstance(k, str) or v not in {'件', '元', *source_units} for k, v in aliases.items()):
            raise ValueError('invalid unit alias')
    except (KeyError, TypeError, ValueError, AttributeError):
        unknown.append('invalid_or_unbound_ledger')
        return result()
    try:
        Draft202012Validator(MODEL_SCHEMA).validate(candidate)
        validate_model(candidate)
    except Exception:
        unknown.append('invalid_candidate')
        return result()
    if sorted(v['name'] for v in candidate['variables']) != names:
        unknown.append('unsupported_variable_mapping')
        return result()
    if candidate['assumptions'] != ledger['allowed_assumptions']:
        unknown.append('unreviewed_assumptions')
    actual_vars = {v['name']: v for v in candidate['variables']}
    for source in ledger['variables']:
        actual = actual_vars[source['name']]
        if any(actual[k] != source[k] for k in ['kind', 'lower', 'upper']):
            issue('source_domain', 'variables.' + source['name'], source)
        if aliases.get(actual['unit']) != source['unit']:
            unknown.append('unsupported_variable_unit:' + source['name'])
    if aliases.get(candidate['objective']['unit']) != objective['unit']:
        unknown.append('unsupported_objective_unit')
    elif (candidate['objective']['sense'] != objective['sense'] or
          _vector(candidate['objective'], names) != _vector(objective, names)):
        issue('source_objective', 'objective', objective)
    grouped = {u: [] for u in source_units}
    for constraint in candidate['constraints']:
        unit = aliases.get(constraint['unit'])
        if unit not in grouped:
            unknown.append('unsupported_resource_unit:' + constraint['unit'])
        else:
            grouped[unit].append(constraint)
    for source in ledger['constraints']:
        candidates = grouped[source['unit']]
        forms = {_constraint(c, names) for c in candidates}
        target = _constraint(source, names)
        if not forms:
            # Unknown units may conceal a missing resource: do not assert a known omission.
            if not any(r.startswith('unsupported_resource_unit:') for r in unknown):
                issue('missing_source_constraint', 'constraints.' + source['name'], source)
        elif len(forms) > 1:
            unknown.append('additional_or_reformulated_constraint:' + source['name'])
        elif target not in forms:
            issue('source_constraint_difference', 'constraints.' + source['name'], source)
    return result()
