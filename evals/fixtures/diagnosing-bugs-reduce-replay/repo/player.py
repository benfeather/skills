def replay(events):
    tabs = 0
    lit = False
    for event in events:
        if event == "open":
            tabs += 1
        if event == "focus" and tabs > 1:
            lit = True
        if event == "close":
            if not tabs:
                raise ValueError("unmatched close")
            tabs -= 1
    return tabs, lit
