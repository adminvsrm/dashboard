"""Đồng bộ mô tả các bản fork bằng GitHub CLI, mặc định chỉ xem trước."""
import argparse
import datetime
import json
import pathlib
import subprocess
import time

def api(path, *args):
    return json.loads(subprocess.check_output(
        ["gh", "api", "--hostname", "github.com", path, *args], encoding="utf8"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Ghi thay đổi vào GitHub")
    args = parser.parse_args()
    if api("user")["login"].lower() != "adminvsrm":
        raise SystemExit("Cần đăng nhập tài khoản adminvsrm.")
    rows = json.loads(pathlib.Path(__file__).with_name("catalog.json").read_text(encoding="utf8"))
    pending = []
    for row in rows:
        if not row["parent"]:
            continue
        name = row["name"]
        path = "repos/adminvsrm/" + name
        repo = api(path)
        if (repo["full_name"] != "adminvsrm/" + name or repo["private"] or
            repo["archived"] or not repo["fork"] or repo["parent"]["full_name"] != row["parent"]):
            print("Bỏ qua vì thông tin đã thay đổi", name)
            continue
        desc = row["description"] + " Nguồn: https://github.com/" + row["parent"]
        if repo["description"] != desc:
            print(name, desc)
            pending.append(dict(path=path, old=repo["description"], new=desc, id=repo["id"]))
    print("Số mô tả cần cập nhật", len(pending))
    if not args.apply or not pending:
        return
    backup = pathlib.Path.home() / datetime.datetime.now().strftime("adminvsrm-about-%Y%m%d-%H%M%S.json")
    with backup.open("x", encoding="utf8") as f:
        json.dump(pending, f, ensure_ascii=False, indent=2)
    print("Bản sao lưu", backup)
    for change in pending:
        current = api(change["path"])
        if current["id"] != change["id"] or current["description"] != change["old"] or current["private"] or not current["fork"]:
            print("Bỏ qua do có thay đổi", change["path"])
            continue
        result = api(change["path"], "-X", "PATCH", "-f", "description=" + change["new"])
        if result["description"] != change["new"]:
            raise RuntimeError(change["path"])
        print("Đã cập nhật", change["path"])
        time.sleep(2)

if __name__ == "__main__":
    main()
