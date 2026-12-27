from io import StringIO
import os, json, re, logging
from datetime import datetime
from zoneinfo import ZoneInfo
import requests, pandas as pd
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://www.paultan.org/jpj-running-number/"
XLSX = os.path.join(HERE, "tracker.xlsx")
HTML = os.path.join(HERE, "dashboard.html")
JSON = os.path.join(HERE, "latest_data.json")
LOG = os.path.join(HERE, "update_log.txt")
logging.basicConfig(filename=LOG, level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def fetch():
    r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    r.raise_for_status()
    tables = pd.read_html(StringIO(r.text))
    for t in tables:
        flat = " ".join(str(v) for v in t.astype(str).values.flatten()).lower()
        if "johor" in flat and "selangor" in flat and ("kedah" in flat or "kuala lumpur" in flat):
            out = []
            for _, row in t.iterrows():
                vals = [str(v).strip() for v in row.tolist()]
                if len(vals) < 3:
                    continue
                state, code, plate = vals[0], vals[1], vals[2]
                if state.lower() in ("area / state", "area/state"):
                    continue
                if state.lower() in ("nan", "none"):
                    continue
                out.append({"state": state, "code": code, "plate": re.sub(r"\s+", "", plate)})
            if len(out) >= 15:
                return out
    raise RuntimeError("找不到预期车牌表格；来源网站可能已改版，旧数据保留。")

def main():
    now = datetime.now(ZoneInfo("Asia/Kuala_Lumpur")).strftime("%Y-%m-%d %H:%M:%S MYT")
    records = fetch()
    old = {}
    if os.path.exists(JSON):
        try:
            old = {x["state"]: x["plate"] for x in json.load(open(JSON, encoding="utf-8")).get("records", [])}
        except Exception:
            pass
    changes = [(x["state"], x["code"], old[x["state"]], x["plate"]) for x in records if x["state"] in old and old[x["state"]] != x["plate"]]
    data = {"updated_at": now, "source": "Paul Tan", "source_url": URL, "records": records}
    with open(JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    wb = load_workbook(XLSX)
    ws = wb["Dashboard"]
    if ws.max_row > 6:
        ws.delete_rows(7, ws.max_row - 6)
    for x in records:
        ws.append([x["state"], x["code"], x["plate"], "未公布" if x["plate"].lower() == "notpublished" else "已取得"])
    ws["B3"] = now
    hs = wb["History"]
    for s, c, b, a in changes:
        hs.append([now, s, c, b, a, URL])
    wb.save(XLSX)
    page = open(HTML, encoding="utf-8").read()
    page = re.sub(
        r"const D=.*?;document\.getElementById",
        "const D=" + json.dumps(data, ensure_ascii=False) + ";document.getElementById",
        page,
        count=1,
        flags=re.S,
    )
    open(HTML, "w", encoding="utf-8").write(page)
    logging.info("Updated %s regions; %s changes", len(records), len(changes))
    print("Updated", len(records), "regions;", len(changes), "plate changes;", now)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.exception("Update failed: %s", e)
        print("Update failed:", e)
        raise
    try: main()
    except Exception as e:
        logging.exception("Update failed: %s",e); print("Update failed:",e); raise
