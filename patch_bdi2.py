import io, ast

p = 'build.py'
s = io.open(p, encoding='utf-8').read()

old = "BDI_RUN = re.compile(r'\\.?[A-Za-z0-9]+(?:[.:/+%$#_@\\-\\u2013][A-Za-z0-9]+)*')"
new = ("_BDI_WORD = r'\\.?[A-Za-z0-9]+(?:[.:/+%$#_@\\-\\u2013][A-Za-z0-9]+)*'\n"
       "# a whole Latin phrase stays one run, so \"Samir Arman\" and \"Strategy Tester\" are not\n"
       "# re-ordered word by word inside an Arabic sentence\n"
       "BDI_RUN = re.compile(_BDI_WORD + r'(?:[ \\u00a0]+' + _BDI_WORD + r')*')")
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('BDI_RUN now spans whole Latin phrases')
