import re
import os

# -------------------------------
# Tokenization
# -------------------------------
token_specification = [
    ('NUM',    r'\d+(\.\d+)?'),   # integer or decimal
    ('OP',     r'[\+\-\*/]'),     # operators
    ('LPAREN', r'\('),
    ('RPAREN', r'\)'),
    ('SKIP',   r'[ \t]+'),
    ('MISMATCH', r'.'),
]

token_regex = re.compile('|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specification))

def tokenize(expr):
    tokens = []
    for m in token_regex.finditer(expr):
        kind = m.lastgroup
        value = m.group()
        if kind == 'NUM':
            tokens.append(('NUM', value))
        elif kind in ('OP', 'LPAREN', 'RPAREN'):
            tokens.append((kind, value))
        elif kind == 'SKIP':
            continue
        else:   # MISMATCH
            return 'ERROR'
    tokens.append(('END', ''))
    return tokens

# -------------------------------
# Recursive Descent Parser
# -------------------------------
def parse(tokens):
    if tokens == 'ERROR':
        return 'ERROR'
    pos = 0
    def current():
        return tokens[pos]
    def eat(expected_type=None, expected_value=None):
        nonlocal pos
        tok = current()
        if expected_type and tok[0] != expected_type:
            raise Exception(f"Expected {expected_type}, got {tok}")
        if expected_value and tok[1] != expected_value:
            raise Exception(f"Expected {expected_value}, got {tok}")
        pos += 1
        return tok
    def expr():
        node = term()
        while current()[0] == 'OP' and current()[1] in ('+', '-'):
            op = eat('OP')[1]
            right = term()
            node = (op, node, right)
        return node
    def term():
        node = factor()
        while current()[0] == 'OP' and current()[1] in ('*', '/'):
            op = eat('OP')[1]
            right = factor()
            node = (op, node, right)
        return node
    def factor():
        tok = current()
        if tok[0] == 'OP' and tok[1] == '-':
            eat('OP')
            return ('neg', factor())
        elif tok[0] == 'NUM':
            val = eat('NUM')[1]
            return float(val) if '.' in val else int(val)
        elif tok[0] == 'LPAREN':
            eat('LPAREN')
            node = expr()
            if current()[0] != 'RPAREN':
                raise Exception("Missing )")
            eat('RPAREN')
            return node
        else:
            raise Exception("Invalid factor")
    try:
        tree = expr()
        if current()[0] != 'END':
            raise Exception("Unexpected token at end")
        return tree
    except Exception:
        return 'ERROR'

# -------------------------------
# Evaluation
# -------------------------------
def eval_tree(tree):
    if tree == 'ERROR':
        return 'ERROR'
    try:
        if isinstance(tree, (int, float)):
            return tree
        if tree[0] == 'neg':
            return -eval_tree(tree[1])
        a = eval_tree(tree[1])
        b = eval_tree(tree[2])
        if a == 'ERROR' or b == 'ERROR':
            return 'ERROR'
        op = tree[0]
        if op == '+': return a + b
        if op == '-': return a - b
        if op == '*': return a * b
        if op == '/':
            if b == 0: return 'ERROR'
            return a / b
        return 'ERROR'
    except Exception:
        return 'ERROR'

# -------------------------------
# Format Tree as String
# -------------------------------
def tree_str(tree):
    if tree == 'ERROR':
        return 'ERROR'
    if isinstance(tree, (int, float)):
        return str(tree)
    if tree[0] == 'neg':
        return f"(neg {tree_str(tree[1])})"
    return f"({tree[0]} {tree_str(tree[1])} {tree_str(tree[2])})"

# -------------------------------
# Format Tokens as String
# -------------------------------
def tokens_str(tokens):
    if tokens == 'ERROR':
        return 'ERROR'
    parts = []
    for typ, val in tokens:
        if typ == 'END':
            parts.append('[END]')
        else:
            parts.append(f'[{typ}:{val}]')
    return ' '.join(parts)

# -------------------------------
# Main evaluate_file function
# -------------------------------
def evaluate_file(input_path: str) -> list[dict]:
    output_path = os.path.join(os.path.dirname(input_path), "output.txt")
    results = []
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    with open(output_path, 'w', encoding='utf-8') as out_f:
        for line in lines:
            line = line.rstrip('\n')
            tokens = tokenize(line)
            tree = parse(tokens) if tokens != 'ERROR' else 'ERROR'
            result = eval_tree(tree)

            # Format result (int if whole number, else 4 decimal places)
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 4)
            elif result == 'ERROR':
                result = 'ERROR'

            # Build output lines
            input_line = f"Input: {line}"
            tree_line = f"Tree: {tree_str(tree)}"
            tokens_line = f"Tokens: {tokens_str(tokens)}"
            result_line = f"Result: {result}"

            # Write to file (blank line between blocks)
            out_f.write(f"{input_line}\n{tree_line}\n{tokens_line}\n{result_line}\n\n")

            # Store in results list
            results.append({
                "input": line,
                "tree": tree_str(tree),
                "tokens": tokens_str(tokens),
                "result": result
            })
    return results

# -------------------------------
# Test (optional)
# -------------------------------
if __name__ == "__main__":
    evaluate_file("sample_input.txt")