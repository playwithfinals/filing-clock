import xml.etree.ElementTree as ET

from filingclock import charts

NS = {"s": "http://www.w3.org/2000/svg"}


def test_the_clock_is_valid_svg_with_one_bar_per_half_hour():
    counts = [0] * 48
    counts[19], counts[33] = 5, 2
    root = ET.fromstring(charts.clock_svg(counts, 90))
    assert len(root.findall("s:path", NS)) == 48
    colors = [p.get("fill") for p in root.findall("s:path", NS)]
    assert colors[19] == charts.ORANGE  # 9:30 am is inside the market session
    assert colors[33] == charts.BLUE  # 4:30 pm is after it
    assert colors[0] == charts.GRID  # an empty slot is drawn as a faint stub
    assert "7" in [t.text for t in root.findall("s:text", NS)]  # the total in the middle


def test_the_clock_handles_a_day_with_no_filings():
    ET.fromstring(charts.clock_svg([0] * 48, 90))


def test_bars_are_in_the_order_given_and_text_is_escaped():
    svg = charts.bars_svg("A & B", "sub <title>", [("X&Y", 10), ("Z", 5)])
    root = ET.fromstring(svg)  # would fail to parse if the text were not escaped
    texts = [t.text for t in root.findall("s:text", NS)]
    assert texts[0] == "A & B" and "X&Y" in texts
    widths = [float(r.get("width")) for r in root.findall("s:rect", NS)[1:]]
    assert widths[0] > widths[1]


def test_bars_with_nothing_to_show_say_so():
    assert "Nothing here yet." in charts.bars_svg("t", "s", [])
