#!/usr/bin/env python3
"""Hand out the 27 November 2026 front page.

The picture lives beside this file as entry.png. This script draws
nothing and fetches nothing: it reads that bundled picture, checks
it is one whole 1024 by 1024 PNG under a mebibyte, and writes an
exact copy to the output path, then proves the copy matches. Run it
plain to write the copy, --check to inspect the bundle without
writing anything, or --list to see the stories on the page.
"""

import hashlib
import os
import sys
from pathlib import Path

MAGIC = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
TAIL = bytes([0, 0, 0, 0]) + b"IEND" + bytes([0xAE, 0x42, 0x60, 0x82])
SIDE = 1024
LIMIT = 1024 * 1024

ITEMS = [
    ("Storm grounds Macy's 100th parade",
     "Thanksgiving nor'easter: gusts to 70 mph, about 900,000 customers "
     "without power, 2,000+ flights delayed and 420 cancelled; New York "
     "and New Jersey under a state of emergency."),
    ("Macy's parade moves to Saturday",
     "First weather postponement in the parade's 100 years; balloons "
     "deflated, NBC airs a 2025 replay, the parade steps off Sat 28 Nov "
     "at 8:30 ET."),
    ("Trump hits 14 economies with new tariffs",
     "China 20%, or 40% if the trade truce lapses on 10 Jan; India 17% "
     "with a deal, 25% without; Vietnam 20% or 35%."),
    ("USTR adds a 10% duty on Brazil's Embraer jets",
     "Washington also proposes higher duties on Brazilian sugar, saying "
     "months of talks made no meaningful progress."),
    ("Zelenskyy warns of a new Russian mass strike",
     "Kyiv says Moscow is readying a mass strike on the energy grid in "
     "the coming days. Russia hit Kyiv overnight, wounding seven."),
    ("Record Russian losses in November",
     "Ukraine's General Staff puts Russian losses at 55,629 killed or "
     "wounded in the first 25 days of November, past October's record."),
    ("Nvidia halts AI server shipments to SE Asia",
     "Dell and Supermicro told buyers in Malaysia, Singapore, Thailand "
     "and Indonesia that orders will not ship under new US export curbs."),
    ("Huang faces Congress on 1 Dec over chip exports",
     "Lawmakers are expected to question Nvidia's chief about chip "
     "exports and national security."),
    ("India marks 18 years since the 26/11 attacks",
     "Mumbai honoured the 166 killed in the 2008 siege, with tributes "
     "at the Gateway of India and the city on high alert."),
    ("India approves a $1.2bn equipment plan",
     "New Delhi will pay to boost domestic production of advanced "
     "construction equipment and cut dependence on Chinese imports."),
    ("Gukesh holds Sindarov in Geneva title opener",
     "The world champion drew Game 1 in 38 moves with black, escaping "
     "severe time trouble against Javokhir Sindarov."),
    ("Qatar GP goes ahead this weekend despite the war",
     "Doha's Formula One race goes ahead, with Jason Derulo on stage "
     "Sunday night; Saudi drivers flood the city as stars stay away."),
    ("Guinea-Bissau delays its elections by two years",
     "The military-led transition put off polls due next month until "
     "November 2028, saying conditions were not in place."),
    ("Houthi forces sit about 60 km from Yemen's Aden",
     "Aden's defenders are digging in as Houthi forces bear down on "
     "the port city across open desert."),
    ("Serbia sets a presidential vote for 27 December",
     "The poll follows October parliamentary elections won by a "
     "student-led protest movement, speaker Aleksandar Cupic said."),
    ("Germany warns Kyiv not to widen the war",
     "Berlin's foreign minister warned Ukraine against geographically "
     "expanding the conflict while affirming its right to self-defence."),
    ("Bank of Korea lifts its rate to 3.25%",
     "The 25bp rise resumes tightening after an October pause, as an "
     "AI export boom keeps growth brisk and inflation above target."),
    ("Brazil inflation eases; UK car output +4.8%",
     "Brazil's mid-November IPCA-15 rose 0.22%, below forecasts; UK "
     "vehicle output grew 4.8% year on year in October."),
    ("Train stabber guilty on 14 counts",
     "Anthony Williams, 33, was convicted over last November's mass "
     "stabbing on a London-bound train; 10 were stabbed. Sentence in "
     "early 2027."),
    ("Sterling steady; Halfords lifts its forecast",
     "Sterling held at $1.3107 after 13 falls in 16 sessions; Halfords "
     "raised the lower end of its annual profit forecast."),
    ("Kushner: Putin showed restraint on nukes",
     "Trump's envoy says Putin agreed not to use nuclear weapons, but "
     "that talks are deadlocked over territory."),
    ("34 states + EU: Russia must stop chemical arms",
     "A joint statement demands Russia stop using toxic chemicals and "
     "riot-control agents as weapons in Ukraine."),
    ("Four Zaporizhzhia police killed in strike",
     "Four investigators with the Zaporizhzhia region police's serious "
     "crimes department were killed in a Russian strike on duty."),
    ("Russian attack kills two in Kharkiv overnight",
     "Russia attacked Kyiv and seven regions overnight with ballistic "
     "missiles and 113 drones; power was cut in seven regions."),
    ("Houthi drone hits Riyadh's tallest tower again",
     "A Houthi drone hit Riyadh's tallest tower for the second time in "
     "less than a week, wounding at least 11 people."),
    ("IMF: Gulf economies to shrink 4.8% in 2026",
     "The Iran war is squeezing Gulf economies; Qatar's is projected "
     "to contract by 15.6%."),
    ("China presses Dutch on Nexperia chip row",
     "Beijing urged the Netherlands to offer a fair, predictable "
     "business climate amid the Nexperia dispute."),
    ("UK car output +4.8% as Jaguar Land Rover recovers",
     "British vehicle output grew to 64,141 units in October after a "
     "cyber incident halted production at Jaguar Land Rover."),
    ("Indian shares end higher on 27 Nov, 2nd day up",
     "Indian equities closed modestly higher after a volatile session, "
     "a second consecutive daily gain."),
    ("Gukesh-Sindarov title match reaches Game 3",
     "The World Chess Championship in Geneva reaches its third game "
     "after Gukesh's 38-move draw in the opener."),
    ("NBC airs a replay of the 2025 parade on Thu",
     "With the 100th parade postponed, NBC televises last year's "
     "parade on Thanksgiving morning instead."),
    ("Mamdani to miss Saturday parade, foot surgery",
     "New York City's mayor will not attend Saturday's rescheduled "
     "parade because of a scheduled foot operation."),
    ("New Jersey under a state of emergency",
     "Governor Mikie Sherrill declared the emergency on Wednesday "
     "ahead of the Thanksgiving storm."),
    ("Avalon, NJ, sees worst flooding in its history",
     "The Jersey Shore town was among the worst hit as coastal "
     "flooding swamped streets from the Carolinas to New England."),
    ("Two rescued from flooded cars in New York",
     "New York City's mayor warned residents not to walk, bike or "
     "drive through flooded areas after two rescues."),
    ("Japan faces 15% tariff, 20% if pledges slip",
     "Japan's rate matches the ceiling agreed in last year's trade "
     "talks, tied to $550 billion of US-bound investment."),
    ("Thailand aims to push US tariff below 18%",
     "Bangkok aims to negotiate down the proposed new US tariff from "
     "its current rate of 12.5%."),
    ("Malaysia consults US to hold tariffs at 19%",
     "Kuala Lumpur will keep consulting Washington to ensure total "
     "tariffs do not exceed 19%."),
    ("Taiwan puts $4.4bn into Alaska LNG project",
     "Taipei is investing in a liquefied natural gas project in Alaska "
     "championed by Trump; details are still to be ironed out."),
    ("Xi-Trump summit expected in Dec, 4th in 2026",
     "The two leaders are expected to meet in December, with trade "
     "issues on the agenda."),
    ("Brazil targets 3% inflation, plus or minus 1.5pp",
     "Brazil's central bank targets 3% inflation; mid-November prices "
     "rose 4.64% year on year."),
    ("Mumbai court acts on six 26/11 accused",
     "A special court issued proclamation orders against six "
     "Pakistan-based accused, including Hafiz Saeed and Lakhvi."),
    ("Murmu leads tributes; zero tolerance on terror",
     "President Droupadi Murmu paid homage to the 26/11 victims; "
     "India repeated its zero-tolerance stance on terrorism."),
    ("Lalu Yadav court setback in hotel scam case",
     "An Indian court ruled against Lalu Yadav, his wife and son in "
     "the railway hotel scam case."),
    ("Email warning names Bachchan home 'Jalsa'",
     "Amitabh Bachchan's Mumbai home was named in an email warning of "
     "26/11-style attacks, Indian media reported."),
    ("Qatar GP: Saudi drivers flood Doha this weekend",
     "Doha's streets are gridlocked with Saudi-registered cars as the "
     "Grand Prix goes ahead despite the war."),
    ("Where are the Gulf's pledged trillions? — Reuters",
     "Reuters asks what happened to the trillions the Gulf pledged to "
     "Trump, as the Iran war squeezes regional economies."),
    ("Houthi attacks push Riyadh schools online",
     "Houthi missile and drone attacks led to online learning orders "
     "in parts of Riyadh, with Saudi schools on autumn break."),
    ("Nvidia's UAE 'free pass' is less free — Reuters",
     "Breakingviews on how the new US chip curbs tighten the terms of "
     "the UAE's access to Nvidia hardware."),
    ("US tariff hearing set for 25 January",
     "The new tariffs would not take effect until after the USTR's "
     "public hearing on 25 January."),
]


def poster():
    """Where the bundled picture sits."""
    return Path(__file__).resolve().parent / "entry.png"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def examine(data):
    """Refuse anything that is not our whole square PNG."""
    if data[:8] != MAGIC:
        raise ValueError("bundled file lacks the PNG magic bytes")
    if len(data) > LIMIT:
        raise ValueError("bundled file is over the 1 MiB limit")
    if data[12:16] != b"IHDR":
        raise ValueError("bundled file's first chunk is not IHDR")
    wide = int.from_bytes(data[16:20], "big")
    tall = int.from_bytes(data[20:24], "big")
    if (wide, tall) != (SIDE, SIDE):
        raise ValueError(f"expected a {SIDE}x{SIDE} image, got {wide}x{tall}")
    if data[-12:] != TAIL:
        raise ValueError("bundled file lacks a proper PNG ending")
    return wide, tall


def show_items():
    for n, (head, body) in enumerate(ITEMS, 1):
        print(f"{n}. {head}")
        print(f"   {body}")


def check_only():
    data = poster().read_bytes()
    wide, tall = examine(data)
    print(f"image: entry.png ({wide}x{tall}, {len(data)} bytes)")
    print(f"sha256: {digest(data)}")
    print("bundle OK: PNG magic, 1024x1024, under 1 MiB, IEND present")
    print(f"stories on the page: {len(ITEMS)}")
    print()
    show_items()
    return 0


def hand_out(dest):
    data = poster().read_bytes()
    examine(data)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    back = dest.read_bytes()
    if digest(back) != digest(data):
        raise ValueError("copy does not match the bundled picture")
    print(f"wrote {dest} ({len(back)} bytes, sha256 {digest(data)})")
    return 0


def usage():
    print("usage: main.py [--output PATH] [--check] [--list]")
    print("  default output: $MAKEFUN_OUTPUT_DIR/entry.png or /output/entry.png")


def run(argv):
    target = None
    mode = "write"
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--check":
            mode = "check"
        elif arg == "--list":
            mode = "list"
        elif arg == "--help":
            usage()
            return 0
        elif arg == "--output" and i + 1 < len(argv):
            i += 1
            target = Path(argv[i])
        elif arg.startswith("--output="):
            target = Path(arg.split("=", 1)[1])
        else:
            print(f"unknown argument: {arg}", file=sys.stderr)
            usage()
            return 2
        i += 1
    if mode == "check":
        return check_only()
    if mode == "list":
        show_items()
        return 0
    if target is None:
        base = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        target = Path(base) / "entry.png"
    return hand_out(target)


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv[1:]))
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        sys.exit(1)
