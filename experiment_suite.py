import argparse
import dataclasses
import json
import multiprocessing
import random
import statistics
import time
from pathlib import Path

import pandas as pd
import pulp


@dataclasses.dataclass
class ProblemData:
    D: int
    FD: float
    CD: float
    AtvSk: list
    ESk: list
    CSk: list
    LSk: list
    QSk: list
    AtvCj: list
    ECj: list
    CCj: list
    LCJ: list
    QCj: list
    AtvRm: list
    LRm: list
    CRm: list
    QRm: list
    Q_total: int
    Q_zone: dict
    blocked_days: set


def solve_cmr_intervals(lambda_scale: float = 1.0):
    model = pulp.LpProblem("Optimize_ECj", pulp.LpMaximize)
    caps = [720, 360, 360, 360, 360, 360]
    lambdas = [9.22e-13, 1.86e-11, 5.66e-10, 3.86e-11, 1.32e-10, 8.79e-15]
    lambdas = [v * lambda_scale for v in lambdas]
    pmax = 1.1549e-6

    ec = [pulp.LpVariable(f"EC{i+1}", lowBound=1, upBound=caps[i], cat="Integer") for i in range(6)]
    model += pulp.lpSum(ec), "maximize_intervals"
    model += pulp.lpSum(lambdas[i] * ec[i] for i in range(6)) <= pmax, "risk_limit"
    model.solve(pulp.PULP_CBC_CMD(msg=False))

    vals6 = [int(round(pulp.value(v))) for v in ec]
    return [vals6[0], vals6[0], vals6[1], vals6[1], vals6[2], vals6[2], vals6[3], vals6[3], vals6[4], vals6[4], vals6[5], vals6[5]]


def build_blocked_days(D: int, offset: int = 91, window: int = 30, cycle: int = 120):
    blocked = set()
    start = offset
    while start <= D:
        for d in range(start, min(start + window, D + 1)):
            blocked.add(d)
        start += cycle
    return blocked


def build_instance(D: int, seed: int, lambda_scale: float, workforce_shift: int, cost_scale: float, blocked_offset_shift: int):
    random.seed(seed)
    ecj = solve_cmr_intervals(lambda_scale=lambda_scale)

    atv_sk = ["AtvSVS", "AtvSVR", "AtvSC1", "AtvSC2", "AtvSP1", "AtvSP2", "AtvSF1", "AtvSF2", "AtvSH1", "AtvSH2", "AtvSA1", "AtvSA2"]
    esk = [720, 720, 720, 720, 360, 360, 360, 360, 360, 360, 360, 360]
    csk = [10000, 10000, 25000, 25000, 25000, 25000, 15000, 15000, 5000, 5000, 15000, 15000]
    lsk = ["L3", "L4", "L3", "L4", "L1", "L2", "L1", "L2", "L1", "L2", "L1", "L2"]
    qsk = [4, 4, 8, 8, 3, 3, 4, 4, 3, 3, 6, 6]

    atv_cj = ["AtvCVS", "AtvCVR", "AtvCC1", "AtvCC2", "AtvCP1", "AtvCP2", "AtvCF1", "AtvCF2", "AtvCH1", "AtvCH2", "AtvCA1", "AtvCA2"]
    ccj = [2000, 2000, 5000, 5000, 1000, 1000, 1000, 1000, 500, 500, 4000, 4000]
    lcj = ["L3", "L4", "L3", "L4", "L1", "L2", "L1", "L2", "L1", "L2", "L1", "L2"]
    qcj = [2, 2, 4, 4, 2, 2, 3, 3, 2, 2, 3, 3]

    atv_rm = ["AtvR1", "AtvR2", "AtvR3", "AtvR4"]
    lrm = ["L1", "L2", "L3", "L4"]
    crm = [10000, 10000, 15000, 15000]
    qrm = [10, 10, 8, 8]

    csk = [int(round(v * cost_scale)) for v in csk]
    ccj = [int(round(v * cost_scale)) for v in ccj]
    crm = [int(round(v * cost_scale)) for v in crm]

    q_total = max(20, 36 + workforce_shift)
    q_zone = {"L1": max(8, 24 + workforce_shift), "L2": max(8, 24 + workforce_shift), "L3": max(8, 20 + workforce_shift), "L4": max(8, 20 + workforce_shift)}
    blocked_days = build_blocked_days(D, offset=91 + blocked_offset_shift)

    return ProblemData(
        D=D,
        FD=50000,
        CD=15000,
        AtvSk=atv_sk,
        ESk=esk,
        CSk=csk,
        LSk=lsk,
        QSk=qsk,
        AtvCj=atv_cj,
        ECj=ecj,
        CCj=ccj,
        LCJ=lcj,
        QCj=qcj,
        AtvRm=atv_rm,
        LRm=lrm,
        CRm=crm,
        QRm=qrm,
        Q_total=q_total,
        Q_zone=q_zone,
        blocked_days=blocked_days,
    )


def init_empty_schedule(data: ProblemData):
    xk = {(d, k): 0 for d in range(1, data.D + 1) for k in range(len(data.AtvSk))}
    xj = {(d, j): 0 for d in range(1, data.D + 1) for j in range(len(data.AtvCj))}
    xr = {(d, m): 0 for d in range(1, data.D + 1) for m in range(len(data.AtvRm))}
    return xk, xj, xr


def nearest_non_blocked(day: int, blocked_days: set):
    d = day
    while d in blocked_days and d > 1:
        d -= 1
    return d


def add_periodic_tasks(data: ProblemData, jitter: int, seed: int):
    random.seed(seed)
    xk, xj, xr = init_empty_schedule(data)
    for k, interval in enumerate(data.ESk):
        phase = random.randint(0, max(0, min(interval - 1, interval // 3)))
        t = max(1, interval - phase)
        while t <= data.D:
            d = nearest_non_blocked(t + random.randint(-jitter, jitter), data.blocked_days)
            d = max(1, min(data.D, d))
            xk[(d, k)] = 1
            t += interval
    for j, interval in enumerate(data.ECj):
        phase = random.randint(0, max(0, min(interval - 1, interval // 3)))
        t = max(1, interval - phase)
        while t <= data.D:
            d = nearest_non_blocked(t + random.randint(-jitter, jitter), data.blocked_days)
            d = max(1, min(data.D, d))
            xj[(d, j)] = 1
            t += interval
    return xk, xj, xr


def ensure_prep_synergy(data: ProblemData, xk, xj, xr):
    for d in range(1, data.D + 1):
        active_zones = set()
        for k in range(len(data.AtvSk)):
            if xk[(d, k)] == 1:
                active_zones.add(data.LSk[k])
        for j in range(len(data.AtvCj)):
            if xj[(d, j)] == 1:
                active_zones.add(data.LCJ[j])
        for z in active_zones:
            m = data.LRm.index(z)
            has_prep = False
            for dp in range(max(1, d - 7), d + 1):
                if xr[(dp, m)] == 1:
                    has_prep = True
                    break
            if not has_prep:
                xr[(d, m)] = 1
    return xk, xj, xr


def compute_workforce_day(data: ProblemData, xk, xj, xr, d: int):
    zone_load = {z: 0 for z in data.Q_zone}
    total = 0
    for k in range(len(data.AtvSk)):
        if xk[(d, k)] == 1:
            z = data.LSk[k]
            zone_load[z] += data.QSk[k]
            total += data.QSk[k]
    for j in range(len(data.AtvCj)):
        if xj[(d, j)] == 1:
            z = data.LCJ[j]
            zone_load[z] += data.QCj[j]
            total += data.QCj[j]
    for m in range(len(data.AtvRm)):
        if xr[(d, m)] == 1:
            z = data.LRm[m]
            zone_load[z] += data.QRm[m]
            total += data.QRm[m]
    return total, zone_load


def repair_workforce(data: ProblemData, xk, xj, xr):
    for d in range(1, data.D + 1):
        if d in data.blocked_days:
            for k in range(len(data.AtvSk)):
                xk[(d, k)] = 0
            for j in range(len(data.AtvCj)):
                xj[(d, j)] = 0
            for m in range(len(data.AtvRm)):
                xr[(d, m)] = 0
            continue
        moved = 0
        while True:
            total, zone_load = compute_workforce_day(data, xk, xj, xr, d)
            overflow_zone = [z for z, v in zone_load.items() if v > data.Q_zone[z]]
            if total <= data.Q_total and not overflow_zone:
                break
            candidates = []
            for k in range(len(data.AtvSk)):
                if xk[(d, k)] == 1:
                    candidates.append(("k", k, data.QSk[k]))
            for j in range(len(data.AtvCj)):
                if xj[(d, j)] == 1:
                    candidates.append(("j", j, data.QCj[j]))
            for m in range(len(data.AtvRm)):
                if xr[(d, m)] == 1:
                    candidates.append(("r", m, data.QRm[m]))
            if not candidates:
                break
            candidates.sort(key=lambda t: t[2], reverse=True)
            kind, idx, _ = candidates[0]
            target = d - 1
            while target > 1 and target in data.blocked_days:
                target -= 1
            if target < 1:
                break
            if kind == "k":
                xk[(d, idx)] = 0
                xk[(target, idx)] = 1
            elif kind == "j":
                xj[(d, idx)] = 0
                xj[(target, idx)] = 1
            else:
                xr[(d, idx)] = 0
                xr[(target, idx)] = 1
            moved += 1
            if moved > 40:
                break
    return xk, xj, xr


def repair_intervals(data: ProblemData, xk, xj):
    for k, e in enumerate(data.ESk):
        e = int(e)
        if e > data.D:
            continue
        days = sorted([d for d in range(1, data.D + 1) if xk[(d, k)] == 1])
        if not days:
            d = nearest_non_blocked(min(e, data.D), data.blocked_days)
            xk[(d, k)] = 1
            days = [d]
        while True:
            days = sorted([d for d in range(1, data.D + 1) if xk[(d, k)] == 1])
            changed = False
            if days[0] > e:
                dnew = nearest_non_blocked(max(1, days[0] - e), data.blocked_days)
                xk[(dnew, k)] = 1
                changed = True
            for i in range(1, len(days)):
                if days[i] - days[i - 1] > e:
                    dnew = nearest_non_blocked(days[i - 1] + e, data.blocked_days)
                    xk[(dnew, k)] = 1
                    changed = True
            if data.D - days[-1] > e:
                dnew = nearest_non_blocked(max(1, data.D - e), data.blocked_days)
                xk[(dnew, k)] = 1
                changed = True
            if not changed:
                break

    for j, e in enumerate(data.ECj):
        e = int(e)
        if e > data.D:
            continue
        days = sorted([d for d in range(1, data.D + 1) if xj[(d, j)] == 1])
        if not days:
            d = nearest_non_blocked(min(e, data.D), data.blocked_days)
            xj[(d, j)] = 1
            days = [d]
        while True:
            days = sorted([d for d in range(1, data.D + 1) if xj[(d, j)] == 1])
            changed = False
            if days[0] > e:
                dnew = nearest_non_blocked(max(1, days[0] - e), data.blocked_days)
                xj[(dnew, j)] = 1
                changed = True
            for i in range(1, len(days)):
                if days[i] - days[i - 1] > e:
                    dnew = nearest_non_blocked(days[i - 1] + e, data.blocked_days)
                    xj[(dnew, j)] = 1
                    changed = True
            if data.D - days[-1] > e:
                dnew = nearest_non_blocked(max(1, data.D - e), data.blocked_days)
                xj[(dnew, j)] = 1
                changed = True
            if not changed:
                break

    return xk, xj


def evaluate_solution(data: ProblemData, xk, xj, xr):
    maint_days = 0
    task_cost = 0
    blocked_viol = 0

    for d in range(1, data.D + 1):
        unavailable = False
        for k in range(len(data.AtvSk)):
            if xk[(d, k)] == 1:
                unavailable = True
                task_cost += data.CSk[k]
        for j in range(len(data.AtvCj)):
            if xj[(d, j)] == 1:
                unavailable = True
                task_cost += data.CCj[j]
        for m in range(len(data.AtvRm)):
            if xr[(d, m)] == 1:
                task_cost += data.CRm[m]
        if unavailable:
            maint_days += 1
        if d in data.blocked_days:
            if any(xk[(d, k)] == 1 for k in range(len(data.AtvSk))) or any(xj[(d, j)] == 1 for j in range(len(data.AtvCj))) or any(xr[(d, m)] == 1 for m in range(len(data.AtvRm))):
                blocked_viol += 1

    interval_viol = 0
    for k, e in enumerate(data.ESk):
        days = [d for d in range(1, data.D + 1) if xk[(d, k)] == 1]
        if e > data.D:
            continue
        if not days:
            interval_viol += 1
            continue
        if data.D - days[-1] > e:
            interval_viol += 1
        for i in range(1, len(days)):
            if days[i] - days[i - 1] > e:
                interval_viol += 1
    for j, e in enumerate(data.ECj):
        days = [d for d in range(1, data.D + 1) if xj[(d, j)] == 1]
        if e > data.D:
            continue
        if not days:
            interval_viol += 1
            continue
        if data.D - days[-1] > e:
            interval_viol += 1
        for i in range(1, len(days)):
            if days[i] - days[i - 1] > e:
                interval_viol += 1

    prep_viol = 0
    for d in range(1, data.D + 1):
        for k in range(len(data.AtvSk)):
            if xk[(d, k)] == 1:
                m = data.LRm.index(data.LSk[k])
                if not any(xr[(dp, m)] == 1 for dp in range(max(1, d - 7), d + 1)):
                    prep_viol += 1
        for j in range(len(data.AtvCj)):
            if xj[(d, j)] == 1:
                m = data.LRm.index(data.LCJ[j])
                if not any(xr[(dp, m)] == 1 for dp in range(max(1, d - 7), d + 1)):
                    prep_viol += 1

    workforce_viol = 0
    for d in range(1, data.D + 1):
        total, zone_load = compute_workforce_day(data, xk, xj, xr, d)
        if total > data.Q_total:
            workforce_viol += 1
        for z, v in zone_load.items():
            if v > data.Q_zone[z]:
                workforce_viol += 1

    unavailable_cost = maint_days * data.CD
    available_revenue = (data.D - maint_days) * data.FD
    profit = available_revenue - task_cost - unavailable_cost
    availability = (data.D - maint_days) / data.D
    feasible = blocked_viol == 0 and interval_viol == 0 and prep_viol == 0 and workforce_viol == 0

    return {
        "profit": profit,
        "availability": availability,
        "downtime_days": maint_days,
        "task_cost": task_cost,
        "blocked_viol": blocked_viol,
        "interval_viol": interval_viol,
        "prep_viol": prep_viol,
        "workforce_viol": workforce_viol,
        "feasible": int(feasible),
    }


def enforce_feasibility(data: ProblemData, xk, xj, xr, max_rounds: int = 8):
    for _ in range(max_rounds):
        xk, xj = repair_intervals(data, xk, xj)
        xk, xj, xr = ensure_prep_synergy(data, xk, xj, xr)
        xk, xj, xr = repair_workforce(data, xk, xj, xr)
        metrics = evaluate_solution(data, xk, xj, xr)
        if metrics["feasible"] == 1:
            return xk, xj, xr, metrics
    metrics = evaluate_solution(data, xk, xj, xr)
    return xk, xj, xr, metrics


def clone_schedule(xk, xj, xr):
    return xk.copy(), xj.copy(), xr.copy()


def run_baseline(data: ProblemData, seed: int):
    xk, xj, xr = add_periodic_tasks(data, jitter=0, seed=seed)
    xk, xj, xr, metrics = enforce_feasibility(data, xk, xj, xr, max_rounds=8)
    return metrics


def run_heuristic(data: ProblemData, seed: int, restarts: int, iters: int, time_budget_sec: float = None):
    random.seed(seed)
    best = None
    best_score = -10**30
    best_xk = best_xj = best_xr = None
    start_time = time.perf_counter()

    def time_exceeded():
        return time_budget_sec is not None and (time.perf_counter() - start_time) >= time_budget_sec

    for r in range(restarts):
        if time_exceeded():
            break

        # After the first 4 restarts, seed 60% of restarts from the incumbent solution
        # with a random perturbation to escape local optima (iterated local search).
        if r >= 4 and best_xk is not None and random.random() < 0.6:
            xk, xj, xr = clone_schedule(best_xk, best_xj, best_xr)
            for _ in range(random.randint(8, 20)):
                kind = random.choice(["k", "j"])
                d = random.randint(1, data.D)
                delta = random.randint(1, 20)
                d2 = max(1, min(data.D, d + (delta if random.random() < 0.5 else -delta)))
                if d == d2 or d in data.blocked_days or d2 in data.blocked_days:
                    continue
                if kind == "k":
                    idx = random.randint(0, len(data.AtvSk) - 1)
                    if xk[(d, idx)] == 1:
                        xk[(d, idx)] = 0
                        xk[(d2, idx)] = 1
                else:
                    idx = random.randint(0, len(data.AtvCj) - 1)
                    if xj[(d, idx)] == 1:
                        xj[(d, idx)] = 0
                        xj[(d2, idx)] = 1
            xk, xj, xr, cur = enforce_feasibility(data, xk, xj, xr, max_rounds=8)
        else:
            xk, xj, xr = add_periodic_tasks(data, jitter=8 + 2 * r, seed=seed + r)
            xk, xj, xr, cur = enforce_feasibility(data, xk, xj, xr, max_rounds=8)

        cur_xk, cur_xj, cur_xr = clone_schedule(xk, xj, xr)

        for _ in range(iters):
            if time_exceeded():
                break
            for _move in range(5):
                if time_exceeded():
                    break
                kind = random.choice(["k", "j"])
                d = random.randint(1, data.D)
                delta = random.randint(1, 15)
                d2 = max(1, min(data.D, d + (delta if random.random() < 0.5 else -delta)))
                if d == d2 or d in data.blocked_days or d2 in data.blocked_days:
                    continue
                if kind == "k":
                    idx = random.randint(0, len(data.AtvSk) - 1)
                    if xk[(d, idx)] == 1:
                        xk[(d, idx)] = 0
                        xk[(d2, idx)] = 1
                else:
                    idx = random.randint(0, len(data.AtvCj) - 1)
                    if xj[(d, idx)] == 1:
                        xj[(d, idx)] = 0
                        xj[(d2, idx)] = 1
            xk, xj, xr, cand = enforce_feasibility(data, xk, xj, xr, max_rounds=6)
            if cand["profit"] > cur["profit"]:
                cur = cand
                cur_xk, cur_xj, cur_xr = clone_schedule(xk, xj, xr)

        if cur["profit"] > best_score:
            best_score = cur["profit"]
            best = cur
            best_xk, best_xj, best_xr = clone_schedule(cur_xk, cur_xj, cur_xr)

    if best is None:
        best = run_baseline(data, seed=seed)
    return best


def build_occurrences(data: ProblemData):
    occurrences = []
    for k, interval in enumerate(data.ESk):
        interval = int(interval)
        occ = 0
        t = interval
        while t <= data.D:
            occurrences.append(("k", k, occ, interval))
            occ += 1
            t += interval
    for j, interval in enumerate(data.ECj):
        interval = int(interval)
        occ = 0
        t = interval
        while t <= data.D:
            occurrences.append(("j", j, occ, interval))
            occ += 1
            t += interval
    return occurrences


def construct_seed_schedule(data: ProblemData, seed: int, jitter: int):
    xk, xj, xr = add_periodic_tasks(data, jitter=jitter, seed=seed)
    xk, xj, xr, metrics = enforce_feasibility(data, xk, xj, xr, max_rounds=8)
    return xk, xj, xr, metrics


def schedule_to_brkga_chromosome(data: ProblemData, xk, xj):
    occurrences = build_occurrences(data)
    task_count = len(data.AtvSk) + len(data.AtvCj)
    occ_count = len(occurrences)

    phase_keys = [0.0 for _ in range(task_count)]
    priority_keys = [0.5 for _ in range(occ_count)]
    offset_keys = [0.5 for _ in range(occ_count)]

    task_days = {}
    for k, interval in enumerate(data.ESk):
        task_days[("k", k)] = sorted(d for d in range(1, data.D + 1) if xk[(d, k)] == 1)
        e = int(interval)
        if task_days[("k", k)]:
            first_day = task_days[("k", k)][0]
            phase = max(0, min(e, e - first_day))
            phase_keys[k] = phase / max(1, e)
    for j, interval in enumerate(data.ECj):
        task_days[("j", j)] = sorted(d for d in range(1, data.D + 1) if xj[(d, j)] == 1)
        e = int(interval)
        if task_days[("j", j)]:
            first_day = task_days[("j", j)][0]
            phase = max(0, min(e, e - first_day))
            phase_keys[len(data.AtvSk) + j] = phase / max(1, e)

    occ_with_days = []
    for occ_pos, (kind, idx, occ_no, interval) in enumerate(occurrences):
        days = task_days.get((kind, idx), [])
        phase_idx = idx if kind == "k" else len(data.AtvSk) + idx
        phase = int(round(phase_keys[phase_idx] * interval))
        base_day = max(1, (occ_no + 1) * int(interval) - phase)
        actual_day = days[occ_no] if occ_no < len(days) else base_day
        offset_span = max(2, min(30, int(interval) // 5))
        raw_offset = max(-offset_span, min(offset_span, actual_day - base_day))
        offset_keys[occ_pos] = (raw_offset / offset_span + 1.0) / 2.0
        occ_with_days.append((actual_day, occ_pos, kind, idx))

    occ_with_days.sort(key=lambda t: (t[0], t[2], t[3]))
    denom = max(1, len(occ_with_days) - 1)
    for rank, (_, occ_pos, _, _) in enumerate(occ_with_days):
        priority_keys[occ_pos] = rank / denom

    return phase_keys + priority_keys + offset_keys


def build_seed_chromosomes(data: ProblemData, seed: int, max_seeds: int):
    seeded = []
    configs = [(seed, 0), (seed + 1, 4), (seed + 2, 8), (seed + 3, 12)]
    for local_seed, jitter in configs[:max_seeds]:
        xk, xj, xr, metrics = construct_seed_schedule(data, local_seed, jitter=jitter)
        if metrics["feasible"] == 1:
            seeded.append(schedule_to_brkga_chromosome(data, xk, xj))
    return seeded


def has_maintenance_on_day(data: ProblemData, xk, xj, day: int):
    return any(xk[(day, k)] == 1 for k in range(len(data.AtvSk))) or any(xj[(day, j)] == 1 for j in range(len(data.AtvCj)))


def score_candidate_day(data: ProblemData, xk, xj, xr, kind: str, idx: int, day: int, target: int):
    if day < 1 or day > data.D or day in data.blocked_days:
        return None

    zone = data.LSk[idx] if kind == "k" else data.LCJ[idx]
    workers = data.QSk[idx] if kind == "k" else data.QCj[idx]
    total, zone_load = compute_workforce_day(data, xk, xj, xr, day)

    # Favor close-to-target placements, but strongly favor same-zone grouping
    score = abs(day - target)

    occupied_day = has_maintenance_on_day(data, xk, xj, day)
    if occupied_day:
        score -= 10.0
    else:
        score += 6.0

    zone_neighbors = 0
    same_day_zone = 0
    for dp in range(max(1, day - 7), min(data.D, day + 7) + 1):
        for k2 in range(len(data.AtvSk)):
            if xk[(dp, k2)] == 1 and data.LSk[k2] == zone:
                zone_neighbors += 1
                if dp == day:
                    same_day_zone += 1
        for j2 in range(len(data.AtvCj)):
            if xj[(dp, j2)] == 1 and data.LCJ[j2] == zone:
                zone_neighbors += 1
                if dp == day:
                    same_day_zone += 1
    score -= 4.0 * zone_neighbors
    score -= 6.0 * same_day_zone

    # Reward reuse of an existing preparatory window in the same zone.
    has_prep = any(xr[(dp, data.LRm.index(zone))] == 1 for dp in range(max(1, day - 7), day + 1))
    if has_prep:
        score -= 8.0
    else:
        score += 4.0

    # Discourage overload before repair is invoked.
    projected_total = total + workers
    projected_zone = zone_load[zone] + workers
    if projected_total > data.Q_total:
        score += 1000.0 + 5.0 * (projected_total - data.Q_total)
    if projected_zone > data.Q_zone[zone]:
        score += 1000.0 + 5.0 * (projected_zone - data.Q_zone[zone])

    return score


def decode_brkga_chromosome(data: ProblemData, chromosome):
    xk, xj, xr = init_empty_schedule(data)
    occurrences = build_occurrences(data)
    task_count = len(data.AtvSk) + len(data.AtvCj)
    occ_count = len(occurrences)

    phase_keys = chromosome[:task_count]
    priority_keys = chromosome[task_count : task_count + occ_count]
    offset_keys = chromosome[task_count + occ_count : task_count + 2 * occ_count]

    ordered = []
    for occ_pos, occ in enumerate(occurrences):
        kind, idx, occ_no, interval = occ
        phase_idx = idx if kind == "k" else len(data.AtvSk) + idx
        phase = int(phase_keys[phase_idx] * interval)
        base_day = max(1, (occ_no + 1) * interval - phase)
        ordered.append((priority_keys[occ_pos], occ_pos, kind, idx, interval, base_day))

    ordered.sort(key=lambda t: t[0])

    for _, occ_pos, kind, idx, interval, base_day in ordered:
        offset_span = max(2, min(30, interval // 5))
        raw_offset = int(round((2.0 * offset_keys[occ_pos] - 1.0) * offset_span))
        target = max(1, min(data.D, base_day + raw_offset))
        candidate_days = []

        zone = data.LSk[idx] if kind == "k" else data.LCJ[idx]
        zone_idx = data.LRm.index(zone)
        for d in range(max(1, target - 45), min(data.D, target + 45) + 1):
            if has_maintenance_on_day(data, xk, xj, d) or any(xr[(dp, zone_idx)] == 1 for dp in range(max(1, d - 7), d + 1)):
                candidate_days.append(d)

        for delta in range(0, offset_span + 1):
            for cand in (target - delta, target + delta):
                if 1 <= cand <= data.D and cand not in candidate_days:
                    candidate_days.append(cand)
        best_day = None
        best_score = None
        for cand in candidate_days:
            score = score_candidate_day(data, xk, xj, xr, kind, idx, cand, target)
            if score is None:
                continue
            if best_score is None or score < best_score:
                best_score = score
                best_day = cand
        if best_day is None:
            best_day = nearest_non_blocked(target, data.blocked_days)
        if kind == "k":
            xk[(best_day, idx)] = 1
        else:
            xj[(best_day, idx)] = 1

        # Materialize zone-sharing pressure immediately by attaching prep when useful.
        m = zone_idx
        if not any(xr[(dp, m)] == 1 for dp in range(max(1, best_day - 7), best_day + 1)):
            xr[(best_day, m)] = 1

    return xk, xj, xr


def mutate_chromosome(chromosome, rng: random.Random, phase_count: int, occ_count: int):
    mutated = chromosome[:]

    phase_mutations = max(1, phase_count // 4)
    for _ in range(phase_mutations):
        pos = rng.randrange(phase_count)
        delta = rng.uniform(-0.18, 0.18)
        mutated[pos] = min(1.0, max(0.0, mutated[pos] + delta))

    priority_start = phase_count
    priority_end = phase_count + occ_count
    for _ in range(max(1, occ_count // 12)):
        a = rng.randrange(priority_start, priority_end)
        b = rng.randrange(priority_start, priority_end)
        mutated[a], mutated[b] = mutated[b], mutated[a]

    offset_start = priority_end
    for _ in range(max(1, occ_count // 8)):
        pos = rng.randrange(offset_start, offset_start + occ_count)
        delta = rng.uniform(-0.22, 0.22)
        mutated[pos] = min(1.0, max(0.0, mutated[pos] + delta))

    return mutated


def local_search_brkga(
    data: ProblemData,
    xk,
    xj,
    xr,
    metrics,
    max_passes: int = 2,
    max_trials_per_pass: int = 24,
    deadline: float = None,
):
    best_xk, best_xj, best_xr = clone_schedule(xk, xj, xr)
    best_metrics = dict(metrics)

    def time_exceeded():
        return deadline is not None and time.perf_counter() >= deadline

    for _ in range(max_passes):
        if time_exceeded():
            break
        improved = False
        occupied_days = [
            d
            for d in range(1, data.D + 1)
            if any(best_xk[(d, k)] == 1 for k in range(len(data.AtvSk)))
            or any(best_xj[(d, j)] == 1 for j in range(len(data.AtvCj)))
        ]

        trials = 0
        for kind in ("k", "j"):
            count = len(data.AtvSk) if kind == "k" else len(data.AtvCj)
            for idx in range(count):
                if time_exceeded():
                    break
                active_days = [
                    d
                    for d in range(1, data.D + 1)
                    if (best_xk[(d, idx)] == 1 if kind == "k" else best_xj[(d, idx)] == 1)
                ]
                zone = data.LSk[idx] if kind == "k" else data.LCJ[idx]
                for day in active_days:
                    if time_exceeded():
                        break
                    candidate_days = []
                    for cand in occupied_days:
                        if cand != day and abs(cand - day) <= 30:
                            candidate_days.append(cand)
                    for delta in (-7, -3, -1, 1, 3, 7):
                        cand = day + delta
                        if 1 <= cand <= data.D and cand not in data.blocked_days and cand != day:
                            candidate_days.append(cand)

                    # Prioritize same-zone occupied days to reinforce prep sharing.
                    same_zone_days = []
                    for cand in candidate_days:
                        same_zone = False
                        for k2 in range(len(data.AtvSk)):
                            if best_xk[(cand, k2)] == 1 and data.LSk[k2] == zone:
                                same_zone = True
                        for j2 in range(len(data.AtvCj)):
                            if best_xj[(cand, j2)] == 1 and data.LCJ[j2] == zone:
                                same_zone = True
                        if same_zone:
                            same_zone_days.append(cand)
                    candidate_days = same_zone_days + [cand for cand in candidate_days if cand not in same_zone_days]

                    seen = set()
                    for cand in candidate_days:
                        if time_exceeded():
                            break
                        if cand in seen:
                            continue
                        seen.add(cand)
                        trials += 1
                        if trials > max_trials_per_pass:
                            break

                        test_xk, test_xj, test_xr = clone_schedule(best_xk, best_xj, best_xr)
                        if kind == "k":
                            test_xk[(day, idx)] = 0
                            test_xk[(cand, idx)] = 1
                        else:
                            test_xj[(day, idx)] = 0
                            test_xj[(cand, idx)] = 1

                        test_xk, test_xj, test_xr, test_metrics = enforce_feasibility(data, test_xk, test_xj, test_xr, max_rounds=4)
                        if test_metrics["feasible"] == 1 and test_metrics["profit"] > best_metrics["profit"]:
                            best_xk, best_xj, best_xr = test_xk, test_xj, test_xr
                            best_metrics = test_metrics
                            improved = True
                            break
                    if improved or trials > max_trials_per_pass:
                        break
                if improved or trials > max_trials_per_pass:
                    break
            if improved or trials > max_trials_per_pass:
                break
        if not improved:
            break

    return best_xk, best_xj, best_xr, best_metrics


def evaluate_brkga_chromosome(data: ProblemData, chromosome, deadline: float = None):
    xk, xj, xr = decode_brkga_chromosome(data, chromosome)
    xk, xj, xr, metrics = enforce_feasibility(data, xk, xj, xr, max_rounds=8)
    if metrics["feasible"] == 1 and not (deadline is not None and time.perf_counter() >= deadline):
        xk, xj, xr, metrics = local_search_brkga(data, xk, xj, xr, metrics, deadline=deadline)
    return metrics


def evaluate_brkga_candidate(task):
    data, chromosome, deadline = task
    return evaluate_brkga_chromosome(data, chromosome, deadline=deadline)


def run_brkga(
    data: ProblemData,
    seed: int,
    population_size: int,
    generations: int,
    elite_frac: float,
    mutant_frac: float,
    elite_bias: float,
    time_budget_sec: float = None,
    workers: int = 1,
):
    rng = random.Random(seed)
    phase_count = len(data.AtvSk) + len(data.AtvCj)
    occ_count = len(build_occurrences(data))
    chrom_len = phase_count + 2 * occ_count
    seed_chromosomes = build_seed_chromosomes(data, seed=seed, max_seeds=max(1, population_size // 4))
    population = [chrom[:] for chrom in seed_chromosomes]
    while len(population) < population_size:
        population.append([rng.random() for _ in range(chrom_len)])
    best = None
    best_score = -10**30
    start_time = time.perf_counter()
    deadline = None if time_budget_sec is None else start_time + time_budget_sec

    elite_count = max(1, int(round(population_size * elite_frac)))
    mutant_count = max(1, int(round(population_size * mutant_frac)))
    if elite_count + mutant_count >= population_size:
        mutant_count = max(1, population_size - elite_count - 1)

    pool = None
    if workers > 1:
        pool = multiprocessing.Pool(processes=workers)

    try:
        for _ in range(generations):
            if deadline is not None and time.perf_counter() >= deadline:
                break
            scored = []

            if pool is None:
                for chrom in population:
                    if deadline is not None and time.perf_counter() >= deadline:
                        break
                    metrics = evaluate_brkga_chromosome(data, chrom, deadline=deadline)
                    scored.append((metrics["profit"], chrom, metrics))
                    if metrics["profit"] > best_score:
                        best_score = metrics["profit"]
                        best = metrics
            else:
                tasks = [(data, chrom, deadline) for chrom in population]
                remaining = max(0.1, deadline - time.perf_counter()) if deadline is not None else None
                async_result = pool.map_async(evaluate_brkga_candidate, tasks)
                try:
                    results = async_result.get(timeout=remaining)
                    for chrom, metrics in zip(population, results):
                        scored.append((metrics["profit"], chrom, metrics))
                        if metrics["profit"] > best_score:
                            best_score = metrics["profit"]
                            best = metrics
                except multiprocessing.TimeoutError:
                    pool.terminate()
                    pool = None
                    break

            if not scored:
                break

            scored.sort(key=lambda t: t[0], reverse=True)
            elites = [chrom for _, chrom, _ in scored[:elite_count]]
            non_elites = [chrom for _, chrom, _ in scored[elite_count:]]
            if not non_elites:
                non_elites = elites

            next_population = [chrom[:] for chrom in elites]

            guided_mutants = max(1, mutant_count // 2)
            while len(next_population) < elite_count + guided_mutants:
                parent = rng.choice(elites)
                next_population.append(mutate_chromosome(parent, rng, phase_count, occ_count))

            while len(next_population) < population_size - mutant_count:
                elite_parent = rng.choice(elites)
                other_parent = rng.choice(non_elites)
                child = []
                for g in range(chrom_len):
                    if rng.random() < elite_bias:
                        child.append(elite_parent[g])
                    else:
                        child.append(other_parent[g])
                next_population.append(child)

            while len(next_population) < population_size:
                next_population.append([rng.random() for _ in range(chrom_len)])

            population = next_population
    finally:
        if pool is not None:
            pool.terminate()
            pool.join()

    if best is None:
        best = evaluate_brkga_chromosome(data, population[0], deadline=deadline)
    return best


def run_exact(data: ProblemData, time_limit: int):
    model = pulp.LpProblem("Exact_Maintenance", pulp.LpMaximize)
    D = data.D
    K = len(data.AtvSk)
    J = len(data.AtvCj)
    M = len(data.AtvRm)

    xk = pulp.LpVariable.dicts("Xk", ((d, k) for d in range(1, D + 1) for k in range(K)), cat="Binary")
    xj = pulp.LpVariable.dicts("Xj", ((d, j) for d in range(1, D + 1) for j in range(J)), cat="Binary")
    xr = pulp.LpVariable.dicts("Xr", ((d, m) for d in range(1, D + 1) for m in range(M)), cat="Binary")
    yd = pulp.LpVariable.dicts("Y", (d for d in range(1, D + 1)), cat="Binary")

    for d in range(1, D + 1):
        model += pulp.lpSum(xk[(d, k)] for k in range(K)) + pulp.lpSum(xj[(d, j)] for j in range(J)) <= (K + J) * yd[d]
        for k in range(K):
            model += xk[(d, k)] <= yd[d]
        for j in range(J):
            model += xj[(d, j)] <= yd[d]

    for d in data.blocked_days:
        for k in range(K):
            model += xk[(d, k)] == 0
        for j in range(J):
            model += xj[(d, j)] == 0
        for m in range(M):
            model += xr[(d, m)] == 0

    for k in range(K):
        e = int(data.ESk[k])
        if e > D:
            continue
        if e == D:
            model += pulp.lpSum(xk[(dp, k)] for dp in range(1, D + 1)) >= 1
            continue
        for d in range(1, D - e + 1):
            model += pulp.lpSum(xk[(dp, k)] for dp in range(d, d + e + 1)) >= 1
        for d in range(e + 1, D + 1):
            model += xk[(d, k)] <= pulp.lpSum(xk[(dp, k)] for dp in range(d - e, d))
    for j in range(J):
        e = int(data.ECj[j])
        if e > D:
            continue
        if e == D:
            model += pulp.lpSum(xj[(dp, j)] for dp in range(1, D + 1)) >= 1
            continue
        for d in range(1, D - e + 1):
            model += pulp.lpSum(xj[(dp, j)] for dp in range(d, d + e + 1)) >= 1
        for d in range(e + 1, D + 1):
            model += xj[(d, j)] <= pulp.lpSum(xj[(dp, j)] for dp in range(d - e, d))

    for d in range(1, D + 1):
        for k in range(K):
            m = data.LRm.index(data.LSk[k])
            model += xk[(d, k)] <= pulp.lpSum(xr[(dp, m)] for dp in range(max(1, d - 7), d + 1))
        for j in range(J):
            m = data.LRm.index(data.LCJ[j])
            model += xj[(d, j)] <= pulp.lpSum(xr[(dp, m)] for dp in range(max(1, d - 7), d + 1))

    for d in range(1, D + 1):
        model += (
            pulp.lpSum(data.QSk[k] * xk[(d, k)] for k in range(K))
            + pulp.lpSum(data.QCj[j] * xj[(d, j)] for j in range(J))
            + pulp.lpSum(data.QRm[m] * xr[(d, m)] for m in range(M))
            <= data.Q_total
        )
        for z in data.Q_zone:
            model += (
                pulp.lpSum(data.QSk[k] * xk[(d, k)] for k in range(K) if data.LSk[k] == z)
                + pulp.lpSum(data.QCj[j] * xj[(d, j)] for j in range(J) if data.LCJ[j] == z)
                + pulp.lpSum(data.QRm[m] * xr[(d, m)] for m in range(M) if data.LRm[m] == z)
                <= data.Q_zone[z]
            )

    task_cost = pulp.lpSum(data.CSk[k] * xk[(d, k)] for d in range(1, D + 1) for k in range(K))
    task_cost += pulp.lpSum(data.CCj[j] * xj[(d, j)] for d in range(1, D + 1) for j in range(J))
    task_cost += pulp.lpSum(data.CRm[m] * xr[(d, m)] for d in range(1, D + 1) for m in range(M))
    revenue = data.FD * D - (data.FD + data.CD) * pulp.lpSum(yd[d] for d in range(1, D + 1))
    model += revenue - task_cost

    solver = pulp.PULP_CBC_CMD(msg=False, options=["ratio 0.03", f"sec {time_limit}"])
    model.solve(solver)
    status = pulp.LpStatus.get(model.status, "Unknown")

    xxk = {(d, k): int(round(pulp.value(xk[(d, k)]) or 0)) for d in range(1, D + 1) for k in range(K)}
    xxj = {(d, j): int(round(pulp.value(xj[(d, j)]) or 0)) for d in range(1, D + 1) for j in range(J)}
    xxr = {(d, m): int(round(pulp.value(xr[(d, m)]) or 0)) for d in range(1, D + 1) for m in range(M)}
    out = evaluate_solution(data, xxk, xxj, xxr)
    out["solver_status"] = status
    return out


def aggregate(df: pd.DataFrame):
    rows = []
    for method in sorted(df["method"].unique()):
        sub = df[df["method"] == method]
        rows.append(
            {
                "method": method,
                "n_runs": int(len(sub)),
                "feasible_rate": float(sub["feasible"].mean()),
                "availability_mean": float(sub["availability"].mean()),
                "availability_std": float(sub["availability"].std(ddof=0)),
                "profit_mean": float(sub["profit"].mean()),
                "profit_std": float(sub["profit"].std(ddof=0)),
                "runtime_sec_mean": float(sub["runtime_sec"].mean()),
                "runtime_sec_std": float(sub["runtime_sec"].std(ddof=0)),
            }
        )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="Reproducible benchmark suite for maintenance scheduling.")
    parser.add_argument("--outdir", type=str, default="experimentos/outputs")
    parser.add_argument("--instances", type=int, default=8)
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--horizons", type=str, default="720,1440")
    parser.add_argument("--methods", type=str, default="baseline,heuristic,brkga,exact")
    parser.add_argument("--exact-max-horizon", type=int, default=360)
    parser.add_argument("--exact-time-limit", type=int, default=90)
    parser.add_argument("--heuristic-restarts", type=int, default=12)
    parser.add_argument("--heuristic-iters", type=int, default=6)
    parser.add_argument("--brkga-population", type=int, default=40)
    parser.add_argument("--brkga-generations", type=int, default=25)
    parser.add_argument("--brkga-elite-frac", type=float, default=0.25)
    parser.add_argument("--brkga-mutant-frac", type=float, default=0.15)
    parser.add_argument("--brkga-bias", type=float, default=0.7)
    parser.add_argument("--brkga-workers", type=int, default=1)
    parser.add_argument("--match-meta-time", action="store_true")
    parser.add_argument("--meta-time-budget-sec", type=float, default=None)
    parser.add_argument("--fixed-lambda-scale", type=float, default=None)
    parser.add_argument("--fixed-workforce-shift", type=int, default=None)
    parser.add_argument("--fixed-cost-scale", type=float, default=None)
    parser.add_argument("--fixed-blocked-shift", type=int, default=None)
    args = parser.parse_args()

    horizons = [int(x.strip()) for x in args.horizons.split(",") if x.strip()]
    methods = [x.strip() for x in args.methods.split(",") if x.strip()]
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    all_rows = []
    t0 = time.perf_counter()

    for h in horizons:
        for inst_id in range(args.instances):
            lambda_scale = args.fixed_lambda_scale if args.fixed_lambda_scale is not None else random.choice([0.8, 1.0, 1.2, 1.4])
            workforce_shift = args.fixed_workforce_shift if args.fixed_workforce_shift is not None else random.choice([-4, 0, 4])
            cost_scale = args.fixed_cost_scale if args.fixed_cost_scale is not None else random.choice([0.9, 1.0, 1.1])
            blocked_shift = args.fixed_blocked_shift if args.fixed_blocked_shift is not None else random.choice([-5, 0, 5])
            for seed in range(args.seeds):
                data = build_instance(
                    D=h,
                    seed=1000 * inst_id + seed,
                    lambda_scale=lambda_scale,
                    workforce_shift=workforce_shift,
                    cost_scale=cost_scale,
                    blocked_offset_shift=blocked_shift,
                )
                matched_meta_budget = None
                heuristic_row = None
                if "heuristic" in methods and (args.match_meta_time or args.meta_time_budget_sec is not None):
                    start = time.perf_counter()
                    heuristic_metrics = run_heuristic(
                        data,
                        seed=30000 + seed,
                        restarts=args.heuristic_restarts,
                        iters=args.heuristic_iters,
                        time_budget_sec=args.meta_time_budget_sec,
                    )
                    heuristic_runtime = time.perf_counter() - start
                    matched_meta_budget = heuristic_runtime if args.match_meta_time else args.meta_time_budget_sec
                    heuristic_row = {
                        "horizon": h,
                        "instance_id": inst_id,
                        "seed": seed,
                        "lambda_scale": lambda_scale,
                        "workforce_shift": workforce_shift,
                        "cost_scale": cost_scale,
                        "blocked_shift": blocked_shift,
                        "method": "heuristic",
                        "runtime_sec": heuristic_runtime,
                    }
                    heuristic_row.update(heuristic_metrics)
                for method in methods:
                    if method == "exact" and h > args.exact_max_horizon:
                        continue
                    if method == "heuristic" and heuristic_row is not None:
                        all_rows.append(dict(heuristic_row))
                        continue
                    start = time.perf_counter()
                    if method == "baseline":
                        metrics = run_baseline(data, seed=20000 + seed)
                    elif method == "heuristic":
                        metrics = run_heuristic(
                            data,
                            seed=30000 + seed,
                            restarts=args.heuristic_restarts,
                            iters=args.heuristic_iters,
                            time_budget_sec=args.meta_time_budget_sec,
                        )
                    elif method == "brkga":
                        metrics = run_brkga(
                            data,
                            seed=40000 + seed,
                            population_size=args.brkga_population,
                            generations=args.brkga_generations,
                            elite_frac=args.brkga_elite_frac,
                            mutant_frac=args.brkga_mutant_frac,
                            elite_bias=args.brkga_bias,
                            time_budget_sec=matched_meta_budget if matched_meta_budget is not None else args.meta_time_budget_sec,
                            workers=args.brkga_workers,
                        )
                    elif method == "exact":
                        metrics = run_exact(data, time_limit=args.exact_time_limit)
                    else:
                        continue
                    runtime_sec = time.perf_counter() - start
                    row = {
                        "horizon": h,
                        "instance_id": inst_id,
                        "seed": seed,
                        "lambda_scale": lambda_scale,
                        "workforce_shift": workforce_shift,
                        "cost_scale": cost_scale,
                        "blocked_shift": blocked_shift,
                        "method": method,
                        "runtime_sec": runtime_sec,
                    }
                    row.update(metrics)
                    all_rows.append(row)

    df = pd.DataFrame(all_rows)
    if df.empty:
        raise RuntimeError("No runs were executed. Check --methods and --horizons.")

    summary = aggregate(df)
    run_seconds = time.perf_counter() - t0

    ts = int(time.time())
    detailed_path = outdir / f"benchmark_detailed_{ts}.csv"
    summary_path = outdir / f"benchmark_summary_{ts}.csv"
    meta_path = outdir / f"benchmark_meta_{ts}.json"

    df.to_csv(detailed_path, index=False)
    summary.to_csv(summary_path, index=False)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "args": vars(args),
                "total_runs": int(len(df)),
                "methods": sorted(df["method"].unique().tolist()),
                "horizons": sorted(df["horizon"].unique().tolist()),
                "runtime_sec_total": run_seconds,
                "python": "use .venv/Scripts/python.exe",
            },
            f,
            indent=2,
        )

    print(f"Detailed results: {detailed_path}")
    print(f"Summary results:  {summary_path}")
    print(f"Meta:             {meta_path}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
