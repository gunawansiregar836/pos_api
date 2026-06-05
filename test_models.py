from models import *
from database import Base, engine

print("Checking all models...")

# List semua tabel yang terdaftar
for table in Base.metadata.tables.keys():
    print(f"✅ Table: {table}")

print(f"\nTotal tables: {len(Base.metadata.tables)}")
