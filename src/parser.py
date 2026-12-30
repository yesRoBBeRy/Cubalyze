from pathlib import Path
from datetime import datetime
import sys
import json

def get_newest():

    #Set path to cubalyze folder
    p = Path(__file__).resolve()
    p = p.parent.parent
    data_dir = p / "data"
    #Creation of a list containing a timestamp and its corresponding file
    valid_files = []
    for path in list(data_dir.glob("cstimer_*.txt")):

        timestamp = path.stem.removeprefix("cstimer_")
        #Verifies file format (doubles with "(1)" are ignored)
        try :
            parsed_dt = datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
        except ValueError:
            continue

        valid_files.append((parsed_dt, path))

    #Verifies existence of cstimer files
    if not valid_files:
        raise FileNotFoundError(f"Searched in {data_dir} for file format cstimer_YYYYMMDD_HHMMSS.txt and found nothing, check format (Notice : Duplicates, containing (1) are not considered).")

    newest = max(valid_files)
    return newest

def json_loader(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError :
            raise json.JSONDecodeError

        properties = data.get("properties")
        #Gets specific properties of each
        session_data = properties.get("sessionData")

        #String value to dictionnary
        session_data_dict = json.loads(session_data)

        return (data, session_data_dict)
        


if __name__ == "__main__":

    newest = ""
    try:
        newest = get_newest()
    except FileNotFoundError as exc:
        print("Exception :", exc)
        sys.exit(1)

    a, b = json_loader(newest[1])

    for key, value in a.items():
        if not key.startswith("session"):
            continue

        key = key.removeprefix("session")

        ID = key
        curr = b.get(key)
        name = curr.get("name")
        solve_c = curr.get("stat")[0]

        print(f"ID : {ID}, Name : {name}, Solve count : {solve_c}")



