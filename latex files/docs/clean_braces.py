import os
import glob

def clean_braces(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace \end{minipage}} with \end{minipage}
    # We do a simple string replacement to avoid regex escaping errors
    old_str = "\\end{minipage}}"
    new_str = "\\end{minipage}"
    
    if old_str in content:
        content = content.replace(old_str, new_str)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed: {file_path}")

# Run across all .tex files in sections
for path in glob.glob("/home/priyanshu_mht/Neural Cryptography/latex files/docs/sections/*.tex"):
    clean_braces(path)

print("Done cleaning braces.")
