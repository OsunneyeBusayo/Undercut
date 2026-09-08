tasks = list(range(1,51))

for i in range(0, len(tasks), 10):
    batch = tasks[i:i + 10]

print(batch)