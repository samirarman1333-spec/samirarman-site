import io, json, subprocess

old = json.loads(subprocess.run(['git', 'show', 'HEAD:data/site.json'], capture_output=True, text=True).stdout)
new = json.load(io.open('data/site.json', encoding='utf-8'))

changes = []


def walk(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                changes.append((path + '/' + k, 'ADDED', str(b[k])[:120]))
            elif k not in b:
                changes.append((path + '/' + k, 'REMOVED', str(a[k])[:120]))
            else:
                walk(a[k], b[k], path + '/' + k)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            changes.append((path, 'LENGTH %d -> %d' % (len(a), len(b)), ''))
        for i in range(min(len(a), len(b))):
            walk(a[i], b[i], path + '/%d' % i)
    else:
        if a != b:
            changes.append((path, str(a)[:90], str(b)[:90]))


walk(old, new)
print('changed paths:', len(changes))
for c in changes:
    print(' -', c[0])
    print('     old:', c[1])
    print('     new:', c[2])
