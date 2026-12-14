import sys, ast, re
for f in sys.argv[1:]:
    print(f)
    for l in open(f):
        if not re.match(r'^\d+ ', l): continue
        i = l.index(' {'); j = l.rindex('}'); h = l[:i]; d = ast.literal_eval(l[i + 1:j + 1])
        print(' ', h[:80], d['ext'], d['e20'], d['treg'], d['cobT'], d['vancj'], d['emp_prod'], d['emp_com'], d['hpico'], d['prims'])
