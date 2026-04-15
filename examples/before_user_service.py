import json
import os

users_db = {}
next_id = 1

def do_stuff(action, data=None, id=None):
    global users_db, next_id
    if action == "create":
        if not data.get("name") or not data.get("email"):
            return {"error": "missing fields"}
        if "@" not in data["email"]:
            return {"error": "bad email"}
        user = {"id": next_id, "name": data["name"], "email": data["email"], "active": True}
        users_db[next_id] = user
        next_id += 1
        # save to file
        with open("users.json", "w") as f:
            json.dump(users_db, f)
        return user
    elif action == "get":
        if id in users_db:
            return users_db[id]
        return {"error": "not found"}
    elif action == "update":
        if id not in users_db:
            return {"error": "not found"}
        if data.get("name"):
            users_db[id]["name"] = data["name"]
        if data.get("email"):
            if "@" not in data["email"]:
                return {"error": "bad email"}
            users_db[id]["email"] = data["email"]
        with open("users.json", "w") as f:
            json.dump(users_db, f)
        return users_db[id]
    elif action == "delete":
        if id not in users_db:
            return {"error": "not found"}
        del users_db[id]
        with open("users.json", "w") as f:
            json.dump(users_db, f)
        return {"ok": True}
    elif action == "list":
        return list(users_db.values())
    elif action == "deactivate":
        if id not in users_db:
            return {"error": "not found"}
        users_db[id]["active"] = False
        with open("users.json", "w") as f:
            json.dump(users_db, f)
        return users_db[id]
    else:
        return {"error": "unknown action"}

# test it
print(do_stuff("create", {"name": "Alice", "email": "alice@test.com"}))
print(do_stuff("create", {"name": "Bob", "email": "bob@test.com"}))
print(do_stuff("list"))
print(do_stuff("update", {"name": "Alice Smith"}, 1))
print(do_stuff("deactivate", id=2))
print(do_stuff("get", id=1))
print(do_stuff("delete", id=2))
print(do_stuff("list"))
