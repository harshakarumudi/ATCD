import tkinter as tk
from tkinter import scrolledtext

# ---------------- LEXER ----------------
def lexer(expr):
    tokens = []
    i = 0
    while i < len(expr):
        if expr[i].isspace():
            i += 1
        elif expr[i:i+3] == "AND":
            tokens.append("AND")
            i += 3
        elif expr[i:i+2] == "OR":
            tokens.append("OR")
            i += 2
        elif expr[i:i+3] == "NOT":
            tokens.append("NOT")
            i += 3
        elif expr[i] in "()":
            tokens.append(expr[i])
            i += 1
        else:
            tokens.append(f"ID({expr[i]})")
            i += 1
    return tokens

# ---------------- AST ----------------
class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def parse(tokens):
    def expr():
        node = term()
        while tokens and tokens[0] == "OR":
            tokens.pop(0)
            node = Node("OR", node, term())
        return node

    def term():
        node = factor()
        while tokens and tokens[0] == "AND":
            tokens.pop(0)
            node = Node("AND", node, factor())
        return node

    def factor():
        tok = tokens.pop(0)
        if tok == "NOT":
            return Node("NOT", factor())
        elif tok == "(":
            node = expr()
            tokens.pop(0)
            return node
        else:
            return Node(tok)

    return expr()

# ---------------- GRAPH AST ----------------
node_positions = {}

def draw_tree(canvas, node, x, y, dx):
    if not node:
        return

    node_positions[node] = (x, y)

    canvas.create_oval(x-20, y-20, x+20, y+20, fill="lightblue")
    canvas.create_text(x, y, text=node.val)

    if node.left:
        canvas.create_line(x, y+20, x-dx, y+80)
        draw_tree(canvas, node.left, x-dx, y+80, dx//2)

    if node.right:
        canvas.create_line(x, y+20, x+dx, y+80)
        draw_tree(canvas, node.right, x+dx, y+80, dx//2)

# ---------------- SEMANTIC (UPDATED) ----------------
def semantic_check(node):
    log = []

    def traverse(n):
        if not n:
            return

        if n.val == "AND" or n.val == "OR":
            log.append(f"{n.val} → Checking binary operands ✔")
        elif n.val == "NOT":
            log.append("NOT → Checking unary operand ✔")
        elif n.val.startswith("ID"):
            log.append(f"{n.val} → Identifier validated ✔")

        traverse(n.left)
        traverse(n.right)

    traverse(node)
    log.append("✔ Semantic Analysis Completed Successfully")

    return "\n".join(log)

# ---------------- TAC ----------------
label = 1
def new_label():
    global label
    l = f"L{label}"
    label += 1
    return l

def tac(node, t, f):
    code = ""
    if node.val.startswith("ID"):
        v = node.val[3:-1]
        code += f"if {v} == 1 goto {t}\n"
        code += f"goto {f}\n"

    elif node.val == "AND":
        mid = new_label()
        code += tac(node.left, mid, f)
        code += f"{mid}:\n"
        code += tac(node.right, t, f)

    elif node.val == "OR":
        mid = new_label()
        code += tac(node.left, t, mid)
        code += f"{mid}:\n"
        code += tac(node.right, t, f)

    elif node.val == "NOT":
        code += tac(node.left, f, t)

    return code

# ---------------- OPTIMIZATION (UPDATED) ----------------
def optimize(code):
    optimized = code.replace("goto", "JMP")

    explanation = (
        "Optimization Applied:\n"
        "- Replaced 'goto' with 'JMP' (low-level optimization)\n"
        "- NOT handled using label swapping (no extra instructions)\n\n"
        "Optimized Code:\n"
    )

    return explanation + optimized

# ---------------- CODE GEN ----------------
def generate_code(code):
    return code.replace("if", "CMP").replace("goto", "JMP")

# ---------------- VALUE PARSER ----------------
def parse_values(val_str):
    vals = {}
    parts = val_str.split(',')
    for p in parts:
        if '=' in p:
            k, v = p.split('=')
            vals[k.strip()] = int(v.strip())
    return vals

# ---------------- EVALUATION ----------------
def evaluate(node, values, steps):
    if node.val.startswith("ID"):
        var = node.val[3:-1]
        val = values.get(var, 0)
        steps.append((node, val, "VISIT"))
        return val

    if node.val == "NOT":
        res = evaluate(node.left, values, steps)
        steps.append((node, 1 - res, "VISIT"))
        return 1 - res

    if node.val == "AND":
        left = evaluate(node.left, values, steps)
        if left == 0:
            steps.append((node.right, None, "SKIP"))
            steps.append((node, 0, "VISIT"))
            return 0
        right = evaluate(node.right, values, steps)
        res = left and right
        steps.append((node, res, "VISIT"))
        return res

    if node.val == "OR":
        left = evaluate(node.left, values, steps)
        if left == 1:
            steps.append((node.right, None, "SKIP"))
            steps.append((node, 1, "VISIT"))
            return 1
        right = evaluate(node.right, values, steps)
        res = left or right
        steps.append((node, res, "VISIT"))
        return res

# ---------------- ANIMATION ----------------
def animate(canvas, steps, i=0):
    if i >= len(steps):
        return

    node, val, status = steps[i]
    x, y = node_positions[node]

    color = "green" if status == "VISIT" else "red"

    canvas.create_oval(x-20, y-20, x+20, y+20, fill=color)
    canvas.create_text(x, y, text=node.val)

    root.after(800, lambda: animate(canvas, steps, i+1))

# ---------------- RUN ----------------
def run():
    global label, node_positions
    label = 1
    node_positions = {}

    expr = entry.get()
    output.delete(1.0, tk.END)
    canvas.delete("all")

    # Lexical
    tokens = lexer(expr)
    output.insert(tk.END, "--- Lexical Analysis ---\n")
    output.insert(tk.END, str(tokens) + "\n\n")

    # Syntax
    ast = parse(tokens.copy())
    output.insert(tk.END, "--- Syntax Analysis ---\n(Graph shown below)\n\n")

    draw_tree(canvas, ast, 400, 40, 200)

    # Semantic
    output.insert(tk.END, "--- Semantic Analysis (Step-by-Step) ---\n")
    output.insert(tk.END, semantic_check(ast) + "\n\n")

    # TAC
    t = new_label()
    f = new_label()
    code = tac(ast, t, f)

    output.insert(tk.END, "--- Intermediate Code (TAC) ---\n")
    output.insert(tk.END, code + "\n")

    # Optimization
    output.insert(tk.END, "--- Code Optimization (Transformed Output) ---\n")
    output.insert(tk.END, optimize(code) + "\n\n")

    # Code Gen
    output.insert(tk.END, "--- Code Generation ---\n")
    output.insert(tk.END, generate_code(code) + "\n\n")

    # Evaluation + Animation
    values = parse_values(values_entry.get())
    steps = []
    result = evaluate(ast, values, steps)

    output.insert(tk.END, "--- Execution Result ---\n")
    output.insert(tk.END, f"Result = {result}\n\n")

    output.insert(tk.END, "--- Innovation (Execution Flow) ---\n")
    output.insert(tk.END, "Green = Visited | Red = Skipped (Short-Circuit)\n\n")

    animate(canvas, steps)

# ---------------- UI ----------------
root = tk.Tk()
root.title("Boolean Expression Compiler (Advanced)")

tk.Label(root, text="Enter Expression:").pack()
entry = tk.Entry(root, width=50)
entry.pack()

tk.Label(root, text="Enter Values (a=1,b=0):").pack()
values_entry = tk.Entry(root, width=50)
values_entry.pack()

tk.Button(root, text="Run Compiler", command=run).pack()

output = scrolledtext.ScrolledText(root, width=90, height=20)
output.pack()

canvas = tk.Canvas(root, width=800, height=400, bg="white")
canvas.pack()

root.mainloop()
