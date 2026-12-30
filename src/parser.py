from pathlib import Path
from datetime import datetime, timezone
import sys, json, csv

#Set path to cubalyze folder
p = Path(__file__).resolve()
p = p.parent.parent

def get_newest():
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

def export_to_csv(raw_data, session_data):

    output_path = p / "outputs" / "solves.csv"

    #Verifies the outputs folder exists, else creates one
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["session_id", "session_name", "solve_idx", "raw_ms", "penalty_code", "eff_ms", "is_dnf", "scramble", "comment", "timestamp_iso"]

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        writer.writeheader()

        
        for key, value in raw_data.items():
            if not key.startswith("session"):
                continue

            session_id = key.removeprefix("session")

            session_name = session_data.get(session_id, {}).get("name", "Unknown")
            print(session_data.get(session_id, {}))

            for i, solve in enumerate(raw_data.get(key, {})):
                #Gets solve info
                solve_idx = i
                penalty_code = solve[0][0]
                raw_ms = solve[0][1]
                is_dnf = False
                eff_ms = raw_ms

                #Set eff_s according to the penalty given
                if penalty_code == -1:
                    is_dnf = True
                    eff_ms == None
                elif penalty_code == 2000:
                    eff_ms += 2000

                scramble = solve[1]
                comment = solve[2]
                #Tries to find timestand, defaults to ""
                timestamp = ""
                try:
                    raw_timestamp = solve[3]
                    if raw_timestamp:
                        timestamp = datetime.fromtimestamp(raw_timestamp, tz=timezone.utc).isoformat()
                except IndexError:
                    print("Timestamp not present")

                #Writes to csv
                writer.writerow({"session_id" : session_id,
                                "session_name" : session_name,
                                "solve_idx" : i,
                                "raw_ms" : raw_ms,
                                "penalty_code" : penalty_code,
                                "eff_ms" : eff_ms,
                                "is_dnf" : is_dnf,
                                "scramble" : scramble,
                                "comment" : comment,
                                "timestamp_iso" : timestamp})





if __name__ == "__main__":

    newest = ""
    try:
        newest = get_newest()
    except FileNotFoundError as exc:
        print("Exception :", exc)
        sys.exit(1)

    raw_data, session_data = json_loader(newest[1])

    for key, value in raw_data.items():
        if not key.startswith("session"):
            continue

        key = key.removeprefix("session")

        ID = key
        curr = session_data.get(key)
        name = curr.get("name")
        solve_c = curr.get("stat")[0]

        print(f"ID : {ID}, Name : {name}, Solve count : {solve_c}")

    export_to_csv(raw_data, session_data)    



