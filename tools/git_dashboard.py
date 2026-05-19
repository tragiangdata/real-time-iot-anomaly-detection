import subprocess
import pandas as pd
import matplotlib.pyplot as plt

# ======================================
# Lấy commit count đã chuẩn hóa từ git
# ======================================

cmd = ["git", "shortlog", "-s", "-n"]

result = subprocess.check_output(cmd).decode("utf-8")

lines = result.strip().split("\n")

authors = []
counts = []

for line in lines:
    parts = line.strip().split("\t")
    if len(parts) == 2:
        count = int(parts[0])
        author = parts[1]
        counts.append(count)
        authors.append(author)

df = pd.DataFrame({
    "author": authors,
    "commits": counts
})

# ======================================
# In bảng
# ======================================

print("\nCommit count by author\n")
print(df)

# ======================================
# Vẽ biểu đồ
# ======================================

plt.figure()

plt.bar(df["author"], df["commits"])

plt.title("Git Commit Count by Author")
plt.xlabel("Author")
plt.ylabel("Commits")

plt.tight_layout()

plt.show()
