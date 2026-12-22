import sys,json,fitz
d=fitz.open(sys.argv[1])
t=[e for e in d.get_toc() if e[0]<=2][3:]
print(json.dumps([e[2] for e in t]))
