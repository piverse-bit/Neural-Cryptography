import re, os, glob

def fix_file(path):
    with open(path, 'r') as f:
        content = f.read()
    
    # Replace \begin{algorithm}[H] ... \end{algorithm} with a figure-like block
    # We convert the whole algorithm to a framed lstlisting
    def alg_to_listing(m):
        inner = m.group(1)
        # Extract caption and label
        cap = re.search(r'\\caption\{([^}]+)\}', inner)
        lab = re.search(r'\\label\{([^}]+)\}', inner)
        cap_text = cap.group(1) if cap else ''
        lab_text = lab.group(1) if lab else ''
        
        # Clean up algorithm2e commands
        inner = re.sub(r'\\caption\{[^}]+\}', '', inner)
        inner = re.sub(r'\\label\{[^}]+\}', '', inner)
        inner = re.sub(r'\\DontPrintSemicolon', '', inner)
        inner = re.sub(r'\\BlankLine', '', inner)
        inner = re.sub(r'\s*\\;', '', inner)
        inner = re.sub(r'\\KwIn\{([^}]+)\}', r'Input:  \1', inner)
        inner = re.sub(r'\\KwOut\{([^}]+)\}', r'Output: \1', inner)
        inner = re.sub(r'\\Return\{([^}]+)\}', r'return \1', inner)
        inner = re.sub(r'\\Return ([^\n]+)', r'return \1', inner)
        inner = re.sub(r'\\KwTo', 'to', inner)
        inner = re.sub(r'\\For\{([^}]+)\}\{', r'for \1 do {', inner)
        inner = re.sub(r'\\ForEach\{([^}]+)\}\{', r'for each \1 do {', inner)
        inner = re.sub(r'\\If\{([^}]+)\}\{', r'if \1 then {', inner)
        inner = re.sub(r'\\While\{([^}]+)\}\{', r'while \1 do {', inner)
        inner = re.sub(r'\\tcc\{([^}]+)\}', r'// \1', inner)
        inner = re.sub(r'\\ElseIf\{([^}]+)\}\{', r'else if \1 {', inner)
        inner = re.sub(r'\\Else\s*\{', 'else {', inner)
        inner = re.sub(r'\\\$', '$', inner)
        # Remove remaining LaTeX commands
        inner = re.sub(r'\\[a-zA-Z]+\*?\{[^}]*\}', '', inner)
        inner = re.sub(r'\\[a-zA-Z]+\*?', '', inner)
        # Cleanup whitespace
        lines = [l.strip() for l in inner.split('\n') if l.strip()]
        inner = '\n'.join(lines)
        
        label_str = f'\\label{{{lab_text}}}' if lab_text else ''
        return (
            f'\n\\begin{{figure}}[htbp]\n'
            f'\\begin{{center}}\\small\n'
            f'\\fbox{{\\begin{{minipage}}{{0.92\\textwidth}}\n'
            f'\\textbf{{Algorithm:}} {cap_text}\n\n'
            f'\\medskip\\hrule\\medskip\n'
            f'\\begin{{verbatim}}\n{inner}\n\\end{{verbatim}}\n'
            f'\\end{{minipage}}}}\n'
            f'\\end{{center}}\n'
            f'\\caption{{{cap_text}}}{label_str}\n'
            f'\\end{{figure}}\n'
        )
    
    content = re.sub(
        r'\\begin\{algorithm\}(?:\[[^\]]*\])?(.*?)\\end\{algorithm\}',
        alg_to_listing,
        content,
        flags=re.DOTALL
    )
    
    with open(path, 'w') as f:
        f.write(content)
    print(f'Fixed: {path}')

for f in glob.glob("/home/priyanshu_mht/Neural Cryptography/latex files/docs/sections/*.tex"):
    fix_file(f)
print("All done.")
