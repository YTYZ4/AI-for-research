"""贝叶斯检测题的数值复核（第 31 至 40 题）。"""


def posterior(p, likelihood_event, likelihood_other):
    event_joint = p * likelihood_event
    return event_joint / (event_joint + (1 - p) * likelihood_other)


def bayes(number, f):
    if number == 35:
        p_A, p_B, w_A = (f[name] for name in ("prior_A", "prior_B", "weight_A"))
        s, false = f["sensitivity"], f["false_positive"]
        joint_A = w_A * (p_A * s + (1 - p_A) * false)
        joint_B = (1 - w_A) * (p_B * s + (1 - p_B) * false)
        event_joint = w_A * p_A * s + (1 - w_A) * p_B * s
        return event_joint / (joint_A + joint_B), joint_B / (joint_A + joint_B)
    p = f["prior"]
    if number == 34:
        return posterior(p, f["sensitivity_A"] * (1 - f["sensitivity_B"]),
                         f["false_positive_A"] * (1 - f["false_positive_B"])),
    if number == 37:
        s_a, s_b = f["sensitivity_A"], f["sensitivity_B"]
        f_a, f_b = f["false_positive_A"], f["false_positive_B"]
        return posterior(p, s_a + s_b - s_a * s_b, f_a + f_b - f_a * f_b),
    if number == 40:
        return f["batch_size"] * (1 - p) * f["false_positive"] <= f["false_positive_limit"],
    s = f["sensitivity"]
    if number == 38:
        return 1 - posterior(p, 1 - s, f["specificity"]),
    false = f["false_positive"]
    if number == 31:
        return posterior(p, s, false),
    if number == 32:
        n = f["batch_size"]
        return n * (p * s + (1 - p) * false), n * p * (1 - s)
    if number == 33:
        return posterior(p, 1 - s, 1 - false),
    if number == 36:
        post = posterior(p, s, false)
        alert, skip = f["false_alert_cost"] * (1 - post), f["missed_event_cost"] * post
        return alert, skip, "alert" if alert < skip else "skip" if skip < alert else "tie"
    if number == 39:
        return posterior(p, (1 - s)**2, (1 - false)**2) < f["release_threshold"],
    raise ValueError(number)
