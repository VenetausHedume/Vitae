with open('scripts/seed_exercises.py', 'r') as f:
    c = f.read()
c = c.replace('"instructions":     ex["instructions"],', '"description":     ex["instructions"],')
with open('scripts/seed_exercises.py', 'w') as f:
    f.write(c)
print('Fixed' if 'description' in c else 'Pattern not found')
