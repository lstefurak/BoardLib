"""Session dates must match the logbook in whatever time zone the browser is in.

Logbook times are the climber's local wall clock with no zone. Converting them
to UTC used to push evening climbs in the Americas into the next day's session.
Runs docs/app.js in Node under several TZ values.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest


DOCS_APP = Path(__file__).resolve().parents[1] / "docs" / "app.js"
NODE = shutil.which("node")

# Both extremes (UTC-11 and UTC+14), both US coasts, and zones east of UTC,
# where early-morning and date-only entries used to land on the previous day.
TIME_ZONES = [
    "UTC",
    "America/New_York",
    "America/Chicago",
    "America/Los_Angeles",
    "Pacific/Pago_Pago",
    "Europe/Berlin",
    "Asia/Kolkata",
    "Pacific/Kiritimati",
]

HARNESS = r"""
const fs = require("fs");
const vm = require("vm");

const stub = () => new Proxy(function () {}, {
  get(target, prop) {
    if (typeof prop === "symbol") return undefined;
    if (prop === "length") return 0;
    return stub();
  },
  apply: () => stub(),
});
const storage = { getItem: () => "", setItem() {}, removeItem() {} };
const sandbox = {
  document: stub(),
  location: { hostname: "localhost" },
  localStorage: storage,
  sessionStorage: storage,
};
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[2], "utf8"), sandbox);
sandbox.dates = JSON.parse(process.argv[3]);
const result = vm.runInContext(`
  (() => {
    const rows = normalizeRows(dates.map((date) => (
      { date, climb_name: "X", angle: "40", tries: "1", is_ascent: "True" }
    )));
    const shown = rows.map((row) => {
      const time = new Date(row.date);
      return time.getHours() + ":" + String(time.getMinutes()).padStart(2, "0");
    });
    return {
      offset: new Date(2026, 5, 3).getTimezoneOffset(),
      session_dates: rows.map((row) => row.session_date),
      shown,
      sessions: summarize(rows).sessions.map((session) => [session.date, session.ascents]),
    };
  })()
`, sandbox);
process.stdout.write(JSON.stringify(result));
"""


def _load(tmp_path, time_zone, dates):
    if NODE is None:
        pytest.skip("node is needed to run docs/app.js")
    harness = tmp_path / "harness.js"
    harness.write_text(HARNESS, encoding="utf-8")
    result = subprocess.run(
        [NODE, str(harness), str(DOCS_APP), json.dumps(dates)],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
        env={**os.environ, "TZ": time_zone},
    )
    return json.loads(result.stdout)


@pytest.mark.parametrize("time_zone", TIME_ZONES)
def test_one_day_of_climbing_stays_one_session(tmp_path, time_zone):
    result = _load(
        tmp_path,
        time_zone,
        ["2026-06-03 00:10:00", "2026-06-03 17:30:00", "2026-06-03 23:50:00"],
    )

    assert result["sessions"] == [["2026-06-03", 3]]
    assert result["shown"] == ["0:10", "17:30", "23:50"]


@pytest.mark.parametrize("time_zone", TIME_ZONES)
def test_every_source_format_keeps_its_written_date(tmp_path, time_zone):
    result = _load(
        tmp_path,
        time_zone,
        [
            "2026-06-03 19:30:00",  # BoardLib CSV
            "2026-06-03T19:30:00.000",  # Lambda JSON
            "2026-06-03T19:30:00.000Z",  # pandas versions that tack on a Z
            "2026-06-03",  # no time of day
            "6/3/2026 19:30",  # re-saved by a spreadsheet
        ],
    )

    assert result["session_dates"] == ["2026-06-03"] * 5
    assert result["shown"] == ["19:30", "19:30", "19:30", "0:00", "19:30"]


def test_the_time_zone_override_reaches_node(tmp_path):
    # Without this, the zone cases above could all pass while running in UTC.
    assert _load(tmp_path, "America/Chicago", [])["offset"] == 300
    assert _load(tmp_path, "Asia/Kolkata", [])["offset"] == -330


def test_unreadable_dates_are_dropped(tmp_path):
    result = _load(
        tmp_path, "America/Chicago", ["", "nan", "2026-02-31 10:00:00", "soon", "2026-06-03 10:00:00"]
    )

    assert result["session_dates"] == ["2026-06-03"]
