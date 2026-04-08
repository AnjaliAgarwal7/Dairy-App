from db_joins import get_user_entries, get_entries_count_per_user, get_entries_count_only_with_entries

username = input("Enter username: ")

# Show entries
#inner join
entries = get_user_entries(username)
if entries:
    print(f"Entries for {username}:")
    for e in entries:
        print(f"Title: {e[0]}, Content: {e[1]}, Date: {e[2]}, Theme: {e[3]}")
else:
    print(f"No entries for {username}")

# Show counts (LEFT JOIN: includes users with 0 entries)
#Left Join
counts = get_entries_count_per_user()
print("\nTotal entries per user (all users):")
for c in counts:
    print(f"{c[0]}: {c[1]}")

# Show counts (INNER JOIN: only users with entries)
counts_inner = get_entries_count_only_with_entries()
print("\nTotal entries per user (only users with entries):")
for c in counts_inner:
    print(f"{c[0]}: {c[1]}")
