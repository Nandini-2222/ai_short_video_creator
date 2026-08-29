import sqlite3

conn = sqlite3.connect("creator_studio.db")
cursor = conn.cursor()

cursor.execute("""
SELECT
    id,
    topic,
    script,
    seo
FROM projects
""")

rows = cursor.fetchall()

for row in rows:
    print("=" * 80)
    print("Project ID:", row[0])
    print("Topic:", row[1])
    print("Script Exists:", row[2] is not None)
    print("SEO Exists:", row[3] is not None)

    if row[3]:
        print("\nSEO Preview:")
        print(row[3][:200])