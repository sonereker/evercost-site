"""Draws Evercost's windows as HTML, with made-up expenses. Sizes come from the app's SwiftUI code."""
import re
from pathlib import Path

ICONS = Path(__file__).parent / "icons"
CATEGORIES = [("Home", "house"), ("Bills", "receipt-text"), ("Car", "car"), ("Health", "heart-pulse"),
              ("Subscriptions", "circle-play"), ("Work", "briefcase")]
# Name, category, amount, times a year, when, countdown, is an estimate
EXPENSES = [
    ("Rent", "Home", 1800, 12, "", "", False),
    ("Home insurance", "Home", 420, 1, "Jun 4", "", False),
    ("Electricity", "Bills", 85, 12, "", "", True),
    ("Internet", "Bills", 60, 12, "", "", False),
    ("Fuel", "Car", 160, 12, "", "", True),
    ("Car insurance", "Car", 1240, 1, "Jan 19", "In 25 days", False),
    ("Gym", "Health", 39.5, 12, "", "", False),
    ("Music", "Subscriptions", 11.99, 12, "", "", False),
    ("Accountant", "Work", 900, 1, "Apr, Oct", "", False),
]


def icon(name, size, kind=""):
    inner = re.search(r"<svg[^>]*>(.*)</svg>", (ICONS / f"{name}.svg").read_text(), re.S)[1]
    inner = " ".join(inner.split())
    return f'<svg class="ic s{size} {kind}" viewBox="0 0 24 24">{inner}</svg>'


def exact(amount):
    return f"${amount:,.0f}" if amount == int(amount) else f"${amount:,.2f}"


def yearly(expenses):
    return sum(e[2] * e[3] for e in expenses)


def whole(amount):
    return f"${int(amount + .5):,}"


VIEWS = {
    "all": ("All expenses", "layers", lambda e: True),
    "monthly": ("Monthly", "repeat", lambda e: e[3] == 12),
    "yearly": ("Yearly", "calendar", lambda e: e[3] == 1),
    "estimates": ("Estimates", "equal-approximately", lambda e: e[6]),
}


def sidebar(view):
    def row(title, name, total, chosen=False):
        return f'<div class="sr{" on" if chosen else ""}">{icon(name, 17)}<span>{title}</span><em>{whole(total)}</em></div>'

    out = ['<div class="side"><div class="lights"><i></i><i></i><i></i></div>']
    for key, (title, name, test) in VIEWS.items():
        total = yearly(filter(test, EXPENSES))
        out.append(row(title, name, total if key == "yearly" else total / 12, key == view))
    out.append(f'<div class="sh"><span>Categories</span>{icon("plus", 16)}</div>')
    for title, name in CATEGORIES:
        out.append(row(title, name, yearly(e for e in EXPENSES if e[1] == title) / 12))
    out.append(f'<div class="tip">{icon("lightbulb", 15)}<div>Let Claude or ChatGPT add expenses for you.<u>Connect…</u></div>{icon("x", 12)}</div></div>')
    return "".join(out)


def expense_row(e, view):
    name, _, amount, times, when, countdown, estimate = e
    timing = when if view == "yearly" else ", ".join(filter(None, ["Monthly" if times == 12 else "Yearly", when]))
    pill = f"<i>{countdown}</i>" if countdown else ""
    price = f"<b><u>~{exact(amount)}</u></b>" if estimate else f"<b>{exact(amount)}</b>"
    return f'<div class="er"><span>{name}{pill}</span><em>{timing}</em>{price}</div>'


def expense_list(view):
    title, _, test = VIEWS[view]
    shown = [e for e in EXPENSES if test(e)]
    total, in_year = yearly(shown), view == "yearly"
    first, second = (f"{whole(total)}</b> a year", f"{whole(total / 12)} a month") if in_year else (f"{whole(total / 12)}</b> a month", f"{whole(total)} a year")
    out = [f'<div class="list"><div class="lh"><div class="lt"><strong>{title}</strong><small>{len(shown)} expenses</small></div><div><div><b>{first}</div><small>{second}</small></div></div>']
    for category, name in CATEGORIES:
        inside = sorted((e for e in shown if e[1] == category), key=lambda e: -e[2] * e[3])
        if not inside: continue
        cost = f"{whole(yearly(inside))} a year" if in_year else f"{whole(yearly(inside) / 12)} a month"
        out.append(f'<div class="gh">{icon(name, 19)}<strong>{category}</strong><em>{cost}</em></div>')
        out += [expense_row(e, view) for e in inside]
    return "".join(out) + "</div>"


ASSISTANT = f"""<div class="veil"></div><div class="setup"><strong>Let your AI assistant fill this in</strong>
<div class="st"><i>1</i><div><p class="sw">Let AI assistants use Evercost<u></u></p><small>They can see, add and change your expenses, and change the main currency. Evercost asks you before anything is deleted. What an assistant reads is sent to the company behind it and stays in your chat history.</small></div></div>
<div class="st"><i>2</i><div><p>Connect yours</p><p class="bs"><u>Add to Claude…</u><u>Copy for Claude Code</u><u>Copy for ChatGPT</u></p></div></div>
<div class="st"><i>3</i><div><p>Give it a statement, a spreadsheet or your notes, and say</p><div class="rq">Find everything I pay every month or every year and add it to Evercost. Ask me about anything you’re not sure of.<u>{icon("copy", 12)}Copy</u></div></div></div>
<div class="dn"><small>Expenses appear here as they’re added.</small><u>Done</u></div></div>"""


def picture(label, inner, kind):
    return f'<div class="{kind}" role="img" aria-label="{label}"><div class="ui" aria-hidden="true" data-nosnippet>{inner}</div></div>'


def window(view, label):
    sheet = ASSISTANT if view == "assistant" else ""
    view = "all" if sheet else view
    tools = f'<div class="tools">{icon("file-plus", 16)}{icon("plus", 17)}</div>'
    kind = "stage with-sheet" if sheet else "stage"
    return picture(label, f'<div class="win">{sidebar(view)}{expense_list(view)}{tools}{sheet}</div>', kind)


def statement(label):
    def row(picked, name, hint, category, amount):
        return (f'<div class="rr"><i class="{"ck" if picked else ""}"></i><span>{name}<small>{hint}</small></span>'
                f'<u>{category}</u><b>{amount}</b></div>')

    monthly = "Every month, last on Nov {}"
    average = "{} payments, average of 3 months"
    return picture(label, '<div class="review"><div class="rh"><strong>Choose what to add</strong><small>214 payments, Sep 1 – Nov 30, 2026</small></div>'
        "<strong>Regular payments</strong>"
        + row(True, "Rent", monthly.format(1), "Home", "$1,800")
        + row(True, "Internet", monthly.format(3), "Bills", "$60")
        + row(True, "Video streaming", monthly.format(21), "Subscriptions", "$17.99")
        + row(True, "Magazine trial", monthly.format(9), "Subscriptions", "$9.99")
        + "<strong>Estimates</strong>"
        + row(False, "Groceries", average.format(31), "Home", "~$600")
        + row(False, "Fuel", average.format(9), "Car", "~$160")
        + '<div class="rf"><u>Cancel</u><u>Add 4 Expenses</u></div></div>', "panel")


def settings(label):
    return picture(label, '<div class="set"><p>Sync with iCloud<u></u></p><p class="ok">'
                   f'{icon("cloud-check", 17)}Synced with iCloud at 9:41 AM</p></div>', "panel")


def both(label):
    """The Mac window with the iPhone beside it, on one background. The screenshot is light, so dark mode shows the drawing."""
    mac = window("all", "").split(">", 1)[1].removesuffix("</div>")
    mac = mac.replace('<div class="win">', '<div class="win"><img class="shot" src="{{file mac.webp}}" alt="" width="1920" height="1400">')
    return f'<div class="stage pair" role="img" aria-label="{label}">{mac}{phone("").replace(' role="img" aria-label=""', "")}</div>'


def phone(label):
    total = yearly(EXPENSES)
    out = ['<div class="scr"><div class="clock">9:41</div>',
           f'<div class="pt"><div><b>{whole(total / 12)}</b><small>a month, {whole(total)} a year</small></div><i>{icon("plus", 27)}</i></div>',
           '<div class="seg">' + "".join(f"<u>{name}</u>" for name in ("All", "Monthly", "Yearly", "Estimates")) + "</div>"]
    for category, name in CATEGORIES[:4]:
        inside = sorted((e for e in EXPENSES if e[1] == category), key=lambda e: -e[2] * e[3])
        out.append(f'<div class="pg">{icon(name, 24)}<strong>{category}</strong><em>{whole(yearly(inside) / 12)}</em></div>')
        for title, _, amount, times, when, _, estimate in inside:
            due = "" if times == 12 else f"<small>Yearly, {when}</small>"
            out.append(f'<div class="pr"><span>{title}{due}</span><b>{"~" * estimate}{exact(amount)}</b></div>')
    return picture(label, "".join(out) + '<div class="soon">Coming soon</div></div>', "phone")


def draw(match):
    name, label = match[1], match[2]
    drawings = {"statement": statement, "phone": phone, "settings": settings, "both": both}
    return drawings[name](label) if name in drawings else window(name, label)
