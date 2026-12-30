from pathlib import Path
from datetime import datetime
import sys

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

def json_loader():
    pass

if __name__ == "__main__":
    newest = ""
    try:
        newest = get_newest()
    except FileNotFoundError as exc:
        print("Exception :", exc)
        sys.exit(1)
    print(newest)



