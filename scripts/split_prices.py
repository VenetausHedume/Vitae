import os

# Split the large SQL file into smaller chunks
with open("scripts/seed_all_prices.sql", "r", encoding="utf-8") as f:
    content = f.read()

# Split on "ON CONFLICT DO NOTHING;" boundaries
parts = content.split("ON CONFLICT DO NOTHING;\n\n")
print(f"Total SQL statements: {len(parts)}")

# Group into files of ~20 statements each (manageable size)
chunk_size = 30
for i in range(0, len(parts), chunk_size):
    chunk = parts[i:i+chunk_size]
    chunk_text = "ON CONFLICT DO NOTHING;\n\n".join(chunk)
    if not chunk_text.strip().endswith("ON CONFLICT DO NOTHING;"):
        chunk_text += "ON CONFLICT DO NOTHING;\n"
    
    fname = f"scripts/prices_chunk_{i//chunk_size + 1}.sql"
    with open(fname, "w", encoding="utf-8") as f:
        f.write(chunk_text)
    fsize = os.path.getsize(fname)
    print(f"  {fname}: {fsize/1024:.0f} KB")

print(f"\nTotal chunks: {len(range(0, len(parts), chunk_size))}")
print("Paste each chunk into Supabase SQL Editor one at a time.")
