import os
import re
import subprocess
from typing import List, Dict, Optional


RULES_FILE = "amongus_rules.in"
FACTS_FILE = "amongus_facts.in"
COMBINED_FILE = "amongus_combined.in"


PLAYERS = ["alice", "bob", "charlie", "dave"]

STATEMENTS = {
    1: "inroom(alice,navigation)",
    2: "inroom(alice,electrical)",
    3: "inroom(bob,security)",
    4: "inroom(bob,shields)",
    5: "inroom(charlie,navigation)",
    6: "inroom(dave,security)",
}

MACE4_PREAMBLE = """\
assign(domain_size,8).
assign(max_models,1).
set(print_models).
"""


def choose_statements(player: str) -> List[str]:
    print(f"\nSelect statements for {player.capitalize()}:")
    for k, stmt in STATEMENTS.items():
        print(f"{k}. {stmt}")
    print("Enter numbers separated by spaces (or press Enter for none):")

    raw = input("> ").strip()
    if not raw:
        return []

    facts: List[str] = []
    for tok in raw.split():
        try:
            idx = int(tok)
            if idx in STATEMENTS:
                facts.append(f"Says({player},{STATEMENTS[idx]}).")
        except ValueError:
            pass
    return facts


def write_facts_file(facts: List[str]) -> None:
    with open(FACTS_FILE, "w") as f:
        f.write("% AUTO-GENERATED TESTIMONIES\n\n")
        for fact in facts:
            f.write(fact + "\n")

def combine_logic_files() -> None:
    with open(COMBINED_FILE, "w") as out:
        out.write(MACE4_PREAMBLE)
        out.write("\n")
        with open(RULES_FILE, "r") as rules:
            out.write(rules.read())
            out.write("\n\n")
        with open(FACTS_FILE, "r") as facts:
            out.write(facts.read())
            out.write("\n\nend_of_list.\n")


def mace4_exists() -> bool:
    r = subprocess.run(["which", "mace4"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return bool(r.stdout.strip())

def run_mace4() -> subprocess.CompletedProcess:
    return subprocess.run(
        ["mace4", "-f", COMBINED_FILE],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )


def parse_constant_functions(output: str, constants: List[str]) -> Dict[str, int]:
    const_map: Dict[str, int] = {}
    for c in constants:
        m = re.search(rf"function\(\s*{re.escape(c)}\s*,\s*\[\s*(\d+)\s*\]\s*\)", output)
        if m:
            const_map[c] = int(m.group(1))
    return const_map

def parse_unary_relation_vector(output: str, pred: str) -> List[int]:
    m = re.search(
        rf"relation\(\s*{re.escape(pred)}\(_\)\s*,\s*\[\s*([0-9,\s]+?)\s*\]\s*\)",
        output
    )
    if not m:
        return []
    nums = re.findall(r"\d+", m.group(1))
    return [int(x) for x in nums]

def extract_impostor_name(output: str) -> Optional[str]:
    const_map = parse_constant_functions(output, PLAYERS)
    imp_vec = parse_unary_relation_vector(output, "Impostor")

    if not const_map or not imp_vec:
        return None
    try:
        impostor_elem = imp_vec.index(1)
    except ValueError:
        return None

    for name, elem in const_map.items():
        if elem == impostor_elem:
            return name
    return None


def main():
    print("AMONG US – FIRST ORDER LOGIC SOLVER")
    print("----------------------------------")

    if not os.path.exists(RULES_FILE):
        print(f"ERROR: Missing {RULES_FILE}")
        return

    if not mace4_exists():
        print("ERROR: 'mace4' not found in PATH.")
        return

    all_facts: List[str] = []
    for p in PLAYERS:
        all_facts.extend(choose_statements(p))

    write_facts_file(all_facts)
    combine_logic_files()

    print("\nRunning Mace4...\n")
    result = run_mace4()

    if "Fatal error" in result.stderr:
        print("Mace4 fatal error:\n")
        print(result.stderr)
        return

    impostor = extract_impostor_name(result.stdout)

    print("RESULT")
    print("------")
    if impostor is None:
        print("Could not parse the impostor from the model output.")
        print("\n--- Mace4 stdout ---\n")
        print(result.stdout)
        return

    print(f"Impostor is: {impostor.capitalize()}")

if __name__ == "__main__":
    main()
