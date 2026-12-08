import json
import re
import sys


def _tokenize(version_str):
    tokens = []
    for part in re.split(r'\.', version_str):
        pre = re.match(r'^(\d+)([a-zA-Z]+)(\d*)$', part)
        if pre:
            tokens.append(int(pre.group(1)))
            tokens.append(ord(pre.group(2)[0]) + int(pre.group(3) or 0))
        elif part.isdigit():
            tokens.append(int(part))
            tokens.append(0)
        else:
            tokens.append(0)
            tokens.append(0)
    return tokens


def _ver_cmp(a, b):
    ta, tb = _tokenize(a), _tokenize(b)
    length = max(len(ta), len(tb))
    ta += [0] * (length - len(ta))
    tb += [0] * (length - len(tb))
    for x, y in zip(ta, tb):
        if x != y:
            return x - y
    return 0


def _ver_key(v):
    return _tokenize(v)


def _parse_constraint(spec_str):
    result = []
    for token in spec_str.split(","):
        m = re.match(r'\s*(>=|<=|!=|==|>|<)\s*([^\s,]+)', token)
        if m:
            result.append((m.group(1), m.group(2)))
    return result


def _parse_dep(dep_str):
    m = re.match(r'^([A-Za-z0-9][A-Za-z0-9._-]*)(.*)', dep_str.strip())
    if not m:
        return dep_str.strip(), []
    return m.group(1), _parse_constraint(m.group(2))


def _satisfies(version, constraints):
    for op, target in constraints:
        c = _ver_cmp(version, target)
        if op == ">=" and not c >= 0:
            return False
        if op == "<=" and not c <= 0:
            return False
        if op == ">" and not c > 0:
            return False
        if op == "<" and not c < 0:
            return False
        if op == "==" and not c == 0:
            return False
        if op == "!=" and not c != 0:
            return False
    return True


def _intersect_lower_bounds(lower_bound_list):
    if not lower_bound_list:
        return None
    return max(lower_bound_list, key=_ver_key)


def _merge_all_groups(constraint_groups):
    lowers = [ver for g in constraint_groups for op, ver in g if op in (">=", ">")]
    uppers = [(op, ver) for g in constraint_groups for op, ver in g if op in ("<=", "<")]
    exact = [(op, ver) for g in constraint_groups for op, ver in g if op in ("==", "!=")]

    merged = []
    floor = _intersect_lower_bounds(lowers)
    if floor is not None:
        merged.append((">=", floor))
    merged.extend(uppers)
    merged.extend(exact)
    return merged


def _pick_by_file_order(entries, root_file_index):
    """Among same-depth entries, keep the one from the latest root line in requirements.in."""
    min_depth = min(depth for depth, _fi, _bo, _reqs in entries)
    at_depth = [(fi, reqs) for depth, fi, _bo, reqs in entries if depth == min_depth]
    at_depth.sort(key=lambda item: item[0], reverse=True)
    return at_depth[0][1]


def resolve(index_path, requirements_path, output_path):
    with open(index_path) as fh:
        index = json.load(fh)

    with open(requirements_path) as fh:
        root_deps = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

    root_file_index = {name: idx for idx, name in enumerate(root_deps)}

    constraint_entries = {}
    queue = []
    bfs_order = 0

    for dep_str in root_deps:
        name, reqs = _parse_dep(dep_str)
        fi = root_file_index.get(dep_str, 0)
        constraint_entries.setdefault(name, [])
        constraint_entries[name].append((0, fi, bfs_order, reqs))
        queue.append((name, 0, fi))
        bfs_order += 1

    selected = {}

    while queue:
        pkg, depth, source_fi = queue.pop(0)

        if pkg in selected:
            continue

        if pkg not in index:
            print(f"error: unknown package '{pkg}'")
            sys.exit(1)

        entries = constraint_entries.get(pkg, [])
        if entries:
            groups = [reqs for _d, _fi, _bo, reqs in entries if reqs]
            if len(groups) > 1:
                depths = {_d for _d, _fi, _bo, reqs in entries if reqs}
                if len(depths) == 1:
                    flat = list(_pick_by_file_order(entries, root_file_index))
                else:
                    flat = _merge_all_groups(groups)
            elif groups:
                flat = list(groups[0])
            else:
                flat = []
        else:
            flat = []

        available = list(index[pkg].keys())
        candidates = sorted([v for v in available if _satisfies(v, flat)], key=_ver_key)

        if not candidates:
            print(f"error: no satisfying version for '{pkg}' under {flat}")
            sys.exit(1)

        chosen = candidates[0]
        selected[pkg] = chosen

        for dep_str in index[pkg][chosen].get("deps", []):
            dep_name, dep_reqs = _parse_dep(dep_str)
            constraint_entries.setdefault(dep_name, [])
            constraint_entries[dep_name].append((depth + 1, source_fi, bfs_order, dep_reqs))
            queue.append((dep_name, depth + 1, source_fi))
            bfs_order += 1

    with open(output_path, "w") as fh:
        for name in sorted(selected):
            fh.write(f"{name}=={selected[name]}\n")


if __name__ == "__main__":
    resolve("packages.json", "requirements.in", "requirements.txt")
