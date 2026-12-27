import sqlite3
import sys

if len(sys.argv) != 2:
    print("Usage: python make_admin.py <email>")
    sys.exit(1)

email = sys.argv[1]
con = sqlite3.connect("dev.db")
cur = con.execute("UPDATE users SET role = 'admin' WHERE email = ?", (email,))
con.commit()
con.close()
print("rows updated:", cur.rowcount)