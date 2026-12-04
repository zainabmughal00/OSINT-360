import hashlib

# Fictional test passwords ONLY - never real ones
test_passwords = {
    "user1": "password123",
    "user2": "qwerty",
    "user3": "Tr0ub4dor&3",
}

with open("sample_data_hashes.txt", "w") as f:
    for user, pw in test_passwords.items():
        h = hashlib.md5(pw.encode()).hexdigest()
        f.write(user + ":" + h + "\n")
        print(user, "->", h)

print("Saved to sample_data_hashes.txt")