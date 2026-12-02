"""Builds data/questions.csv from the hand-written question list below.

Every question is written the way a student describes a problem at the desk.
Each one is labeled with its category and the one article that answers it.
About 1 in 4 questions per article goes to the test split so we can check
the classifier and retrieval on questions they never trained on.

Run: python scripts/make_questions.py
"""
import csv
from pathlib import Path

QUESTIONS = {
    ("Wi-Fi", "wifi_which_network"): [
        "which wifi am I supposed to use on campus",
        "what's the difference between Stanford and eduroam and Stanford Visitor",
        "there are three stanford networks which one should I pick",
        "should I join eduroam or stanford in my dorm",
        "new student, what network do I connect my laptop to",
        "is Stanford Visitor ok for students to use",
    ],
    ("Wi-Fi", "wifi_register_stanford"): [
        "how do I register my new laptop on the stanford network",
        "joined Stanford wifi but the registration page never showed up",
        "new phone needs to get on stanford wifi",
        "it says my device is not registered for use on the Stanford network",
        "where do I register my ipad for wifi",
        "got a new macbook how do I get it online in my dorm",
        "the stanford wifi keeps sending me to a welcome page",
    ],
    ("Wi-Fi", "wifi_eduroam"): [
        "how do I log into eduroam",
        "eduroam keeps rejecting my sunet password",
        "what username do I use for eduroam",
        "eduroam says incorrect username or password but it's right",
        "how do I set up cardinal key so eduroam connects automatically",
        "can I use eduroam when I visit another university",
    ],
    ("Wi-Fi", "wifi_eduroam_certificate"): [
        "my laptop shows a certificate warning when joining eduroam",
        "android phone won't connect to eduroam after an update",
        "should I trust the radius-cert certificate",
        "eduroam stopped working on my samsung phone",
        "certificate not trusted popup on eduroam",
    ],
    ("Wi-Fi", "wifi_private_address"): [
        "my iphone keeps asking me to register again every few days",
        "how do I turn off private wifi address",
        "phone was registered but now it says unregistered again",
        "what is random hardware address on windows and should it be off",
        "android use device mac setting for stanford wifi",
        "my mac keeps bringing up the registration page even though I registered",
    ],
    ("Wi-Fi", "wifi_forget_rejoin"): [
        "how do I forget a wifi network on my laptop",
        "laptop keeps auto joining the wrong network",
        "changed my sunet password and now wifi won't connect",
        "how do I make my computer prefer stanford over other networks",
        "my phone always picks the wrong wifi first",
    ],
    ("Wi-Fi", "wifi_visitor_slow"): [
        "my wifi is super slow and I'm on Stanford Visitor",
        "can't access library databases on the visitor network",
        "searchworks articles won't open from my dorm, I'm on visitor wifi",
        "why does my connection cap at like 8 mbps",
        "the visitor wifi keeps logging me out",
    ],
    ("Wi-Fi", "wifi_stopped_working"): [
        "my laptop was working on wifi yesterday and now it won't connect at all",
        "wifi stopped working after I updated my phone",
        "computer connected fine last quarter but not anymore",
        "my device used to be on stanford wifi now it can't join",
        "everything was fine until today and now no wifi",
    ],
    ("Wi-Fi", "wifi_slow_dropping"): [
        "wifi keeps dropping in my room",
        "internet is really laggy on eduroam",
        "my connection cuts out every few minutes",
        "slow wifi in my dorm even on stanford network",
        "zoom keeps freezing because the wifi is bad",
        "speed test shows really low download on stanford wifi",
    ],
    ("Wi-Fi", "wifi_linux"): [
        "how do I connect my ubuntu laptop to wifi",
        "linux laptop can't do the stanford registration page",
        "arch linux wifi setup on campus",
        "which network should a linux computer use",
    ],
    ("Wi-Fi", "wifi_guest_access"): [
        "my parents are visiting how do they get wifi",
        "can I sponsor a guest wifi account for a friend",
        "wifi for guests at my club event",
        "how does a visitor from another school get online",
        "my friend visiting needs internet for the weekend",
    ],
    ("Wi-Fi", "wifi_registration_errors"): [
        "error says non-routable IP address",
        "registration page says device not approved",
        "I keep getting a non routable ip error on my laptop",
        "what does device not approved mean on stanford wifi",
    ],
    ("Wi-Fi", "wifi_off_campus"): [
        "I'm at home and can't open a stanford only website",
        "how do I access stanford resources off campus",
        "do I need vpn to reach stanford stuff from another university",
        "library site says access denied when I'm off campus",
    ],
    ("Hardware setup", "hw_console_register"): [
        "my xbox connects to wifi but nothing loads",
        "how do I get my playstation online in my dorm",
        "nintendo switch won't connect to stanford wifi",
        "ps5 says connected but no internet",
        "how do I register my game console",
        "xbox series x setup on campus network",
        "my switch can't get past the network test",
    ],
    ("Hardware setup", "hw_find_mac"): [
        "where do I find the mac address on my xbox",
        "how do I find the hardware address of my ps5",
        "what is a mac address and where is it on my switch",
        "the registration tool is asking for a mac address what is that",
        "which mac address do I use wired or wireless",
    ],
    ("Hardware setup", "hw_streaming_tv"): [
        "how do I connect my roku to campus wifi",
        "my smart tv won't connect to stanford",
        "fire tv stick setup in my dorm",
        "apple tv can't join the network",
        "how do I get a chromecast working on campus",
    ],
    ("Hardware setup", "hw_smart_speaker"): [
        "how can I set up my alexa in my dorm",
        "my echo dot won't connect to wifi",
        "google home can't connect to stanford network",
        "how do I register my smart speaker",
        "my amazon echo setup keeps failing",
    ],
    ("Hardware setup", "hw_ethernet"): [
        "how do I use the ethernet port in my room",
        "I have a usb c ethernet adapter how do I register it",
        "can I plug my console into the wall with a cable",
        "my macbook needs a dongle for ethernet, how do I set it up",
        "wired internet in my dorm isn't working",
    ],
    ("Hardware setup", "hw_gsb_residents"): [
        "I live in schwab how do I register my xbox",
        "jack mcdonald hall resident needs to register a smart tv",
        "GSB housing device registration for my playstation",
        "the residential network tool doesn't work for me in schwab",
    ],
    ("Hardware setup", "hw_printer"): [
        "how do I connect a printer",
        "my wireless printer won't connect to stanford wifi",
        "need help adding a printer in my dorm",
        "can I print to my hp printer from my laptop on campus",
    ],
    ("Hardware setup", "hw_console_nat"): [
        "xbox says NAT type strict",
        "can't join multiplayer on my ps5 but it's online",
        "party chat doesn't work on my xbox in the dorm",
        "my switch online works but I can't match with friends",
    ],
    ("Outside support", "out_scope"): [
        "can you help me with my canvas assignment",
        "what's on the dining hall menu",
        "can you fix my code for cs106b",
        "do you do tutoring here",
        "can you help me choose classes",
    ],
    ("Outside support", "out_stanford_owned"): [
        "my lab laptop owned by the department won't connect",
        "the stanford owned computer from my job needs software",
        "work laptop from my department has a problem",
        "can you fix my research group's computer",
    ],
    ("Outside support", "out_after_hours"): [
        "who do I call when student tech support is closed",
        "it's late at night and my internet is down who can help",
        "is there tech help on the weekend",
        "urgent wifi issue after hours",
    ],
    ("Outside support", "out_home_network_device"): [
        "my smart plug needs a wifi password and stanford doesn't have one",
        "can I buy my own router for my room",
        "my security camera only works on home wifi",
        "my device says it needs a 2.4ghz home network",
        "can I set up my own wifi network in the dorm",
    ],
    ("Outside support", "out_personal_accounts"): [
        "my instagram account was hacked can you recover it",
        "I'm locked out of my personal gmail",
        "someone got into my steam account",
        "can you reset my tiktok password",
        "my snapchat got hacked",
    ],
    ("Outside support", "out_hardware_repair"): [
        "can you repair my broken phone screen",
        "my laptop battery won't charge anymore",
        "I spilled water on my macbook",
        "my laptop screen is cracked can you fix it",
        "can I borrow a laptop while mine is being repaired",
    ],
}


def main():
    rows = []
    for (category, article_id), questions in QUESTIONS.items():
        for i, question in enumerate(questions):
            # every 4th question (index 1, 5, ...) is held out for testing
            split = "test" if i % 4 == 1 else "train"
            rows.append({"question": question, "category": category,
                         "article_id": article_id, "split": split})
    out = Path(__file__).resolve().parent.parent / "data" / "questions.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["question", "category", "article_id", "split"])
        writer.writeheader()
        writer.writerows(rows)
    n_test = sum(r["split"] == "test" for r in rows)
    print(f"wrote {len(rows)} questions ({len(rows) - n_test} train, {n_test} test) to {out}")


if __name__ == "__main__":
    main()
