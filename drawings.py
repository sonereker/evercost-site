"""Draws Evercost's windows as HTML, with made-up expenses. Sizes come from the app's SwiftUI code."""
import re
from pathlib import Path

ICONS = Path(__file__).parent / "icons"
CATEGORIES = [("Home", "house"), ("Bills", "receipt-text"), ("Car", "car"), ("Health", "heart-pulse"),
              ("Subscriptions", "circle-play"), ("Work", "briefcase")]
INCOME = 3600
# Name, category, amount, times a year, when, countdown, is an estimate
EXPENSES = [
    ("Rent", "Home", 1800, 12, "", "", False),
    ("Home insurance", "Home", 420, 1, "Jun 4", "", False),
    ("Electricity", "Bills", 85, 12, "", "", True),
    ("Internet", "Bills", 60, 12, "", "", False),
    ("Fuel", "Car", 160, 12, "", "", True),
    ("Car insurance", "Car", 1240, 1, "Jan 19", "In 23 days", False),
    ("Gym", "Health", 39.5, 12, "", "", False),
    ("Music", "Subscriptions", 11.99, 12, "", "", False),
    ("Accountant", "Work", 900, 1, "Apr, Oct", "", False),
]


def shapes(name):
    return " ".join(re.search(r"<svg[^>]*>(.*)</svg>", (ICONS / f"{name}.svg").read_text(), re.S)[1].split())


def icon(name, size, kind=""):
    return f'<svg class="ic s{size} {kind}" viewBox="0 0 24 24">{shapes(name)}</svg>'


def sign(match):
    """An icon beside the page's own text, for {{icon name}}."""
    return f'<svg class="em" viewBox="0 0 24 24" aria-hidden="true">{shapes(match[1])}</svg>'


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
    def row(title, name, total, chosen=False, kind=""):
        return f'<div class="sr{" on" if chosen else ""}">{icon(name, 17, kind)}<span>{title}</span><em>{whole(total)}</em></div>'

    out = ['<div class="side"><div class="lights"><i></i><i></i><i></i></div>']
    for key, (title, name, test) in VIEWS.items():
        total = yearly(filter(test, EXPENSES))
        out.append(row(title, name, total if key == "yearly" else total / 12, key == view))
    out.append(f'<div class="sh"><span>Categories</span>{icon("plus", 16)}</div>')
    for title, name in CATEGORIES:
        out.append(row(title, name, yearly(e for e in EXPENSES if e[1] == title) / 12, kind="c-" + name))
    out.append(f'<div class="tip">{icon("lightbulb", 15)}<div>Let Claude or ChatGPT add expenses for you.<u>Connect…</u></div>{icon("x", 12)}</div></div>')
    return "".join(out)


def expense_row(e, view):
    name, _, amount, times, when, countdown, estimate = e
    timing = when if view == "yearly" else ", ".join(filter(None, ["Monthly" if times == 12 else "Yearly", when]))
    pill = f"<i>{countdown}</i>" if countdown else ""
    price = f"<b><u>~{exact(amount)}</u></b>" if estimate else f"<b>{exact(amount)}</b>"
    return f'<div class="er"><span>{name}{pill}</span><em>{timing}</em>{price}</div>'


def share_bar(expenses, space, has_left=False, chosen=None):
    """A color for each category, largest first. The small ones keep 6 points, like in the app."""
    parts = sorted(((yearly(e for e in expenses if e[1] == title) / 12, name) for title, name in CATEGORIES), reverse=True)
    parts = [part for part in parts if part[0]]
    left = (space - 2) * (1 - yearly(EXPENSES) / 12 / INCOME) + 2 if has_left else 0
    space -= left + 2 * (len(parts) - 1)
    large = len(parts)
    while parts[large - 1][0] / sum(p[0] for p in parts[:large]) * (space - 6 * (len(parts) - large)) < 6:
        large -= 1
    free, most = space - 6 * (len(parts) - large), sum(p[0] for p in parts[:large])
    widths = [amount / most * free if n < large else 6 for n, (amount, _) in enumerate(parts)]
    inside = "".join(f'<i class="b-{name}{" pale" if chosen not in (None, name) else ""}" style="flex-grow:{width:.0f}"></i>' for width, (_, name) in zip(widths, parts))
    return f'<div class="sb">{inside}{f"""<i style="flex-grow:{left - 2:.0f}"></i>""" if left else ""}</div>'


def group_title(title, name, cost, folds=True):
    fold = icon("chevron-down", 15) if folds else ""
    return f'<div class="gh">{icon(name, 19, "c-" + name)}<strong>{title}</strong>{fold}<em>{cost}</em></div>'


def left_line():
    return f'<div class="lf"><span><strong>{whole(INCOME - int(yearly(EXPENSES) / 12 + .5))}</strong> left</span><em>of {whole(INCOME)} a month</em></div>'


def expense_list(view):
    title, _, test = VIEWS[view]
    shown = [e for e in EXPENSES if test(e)]
    total, in_year = yearly(shown), view == "yearly"
    first, second = (f"{whole(total)}</b> a year", f"{whole(total / 12)} a month") if in_year else (f"{whole(total / 12)}</b> a month", f"{whole(total)} a year")
    out = [f'<div class="list"><div class="lh"><div class="lt"><strong>{title}</strong><small>{len(shown)} expenses</small></div><div><div><b>{first}</div><small>{second}</small></div></div>', share_bar(shown, 648, view == "all")]
    if view == "all": out.append(left_line())
    for category, name in CATEGORIES:
        inside = sorted((e for e in shown if e[1] == category), key=lambda e: -e[2] * e[3])
        if not inside: continue
        cost = f"{whole(yearly(inside))} a year" if in_year else f"{whole(yearly(inside) / 12)} a month"
        out.append(group_title(category, name, cost))
        out += [expense_row(e, view) for e in inside]
    return "".join(out) + "</div>"


ASSISTANT = f"""<div class="veil"></div><div class="setup"><strong>Let your AI assistant fill this in</strong>
<div class="st"><i>1</i><div><p class="sw">Let AI assistants use Evercost<u></u></p><small>They can see, add and change your expenses, and change the main currency. Evercost asks you before anything is deleted. What an assistant reads is sent to the company behind it and stays in your chat history.</small></div></div>
<div class="st"><i>2</i><div><p>Connect yours</p><p class="bs"><u>Add to Claude…</u><u>Copy for Claude Code</u><u>Copy for ChatGPT</u></p></div></div>
<div class="st"><i>3</i><div><p>Give it a statement, a spreadsheet or your notes, and say</p><div class="rq">Find everything I pay every month or every year and add it to Evercost. Ask me about anything you’re not sure of.<u>{icon("copy", 12)}Copy</u></div></div></div>
<div class="dn"><small>Expenses appear here as they’re added.</small><u>Done</u></div></div>"""


def picture(label, inner, kind):
    return f'<div class="{kind}" role="img" aria-label="{label}"><div class="ui" aria-hidden="true" data-nosnippet>{inner}</div></div>'


TOOLS = f'<div class="tools">{icon("file-plus", 16)}{icon("plus", 17)}</div>'


def window(view, label):
    sheet = ASSISTANT if view == "assistant" else ""
    view = "all" if sheet else view
    kind = "stage with-sheet" if sheet else "stage"
    return picture(label, f'<div class="win">{sidebar(view)}{expense_list(view)}{TOOLS}{sheet}</div>', kind)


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


def screenshot(name, kind, width, height):
    """A picture of the app, with its own version for dark mode."""
    return (f'<picture><source srcset="{{{{file {name}-dark.webp}}}}" media="(prefers-color-scheme:dark)">'
            f'<img class="{kind}" src="{{{{file {name}.webp}}}}" alt="" width="{width}" height="{height}"></picture>')


def devices(label):
    """The iPad with the iPhone in front of it."""
    return (f'<div class="duo" role="img" aria-label="{label}"><div class="ipad">{screenshot("ipad", "", 1600, 1103)}</div>'
            f'<div class="phone">{screenshot("iphone", "scr", 780, 1688)}</div></div>')


def androids(label):
    """The Android tablet with the phone in front of it."""
    return (f'<div class="duo android" role="img" aria-label="{label}"><div class="ipad">{screenshot("android-tablet", "", 1600, 1000)}</div>'
            f'<div class="phone">{screenshot("android-phone", "scr", 780, 1734)}</div></div>')


def demo():
    """The first look of the window on the homepage, which site/home.js takes over."""
    return f'{sidebar("all")}{expense_list("all")}{TOOLS}'


def demo_data():
    names = [name for _, name, _ in VIEWS.values()] + [name for _, name in CATEGORIES] + ["chevron-down", "search", "plus", "file-plus"]
    return {"icons": {name: icon(name, 17) for name in names}, "categories": CATEGORIES, "expenses": EXPENSES, "income": INCOME}


def draw(match):
    name, label = match[1], match[2]
    drawings = {"statement": statement, "devices": devices, "androids": androids}
    return drawings[name](label) if name in drawings else window(name, label)
