"""Create an editable linear diagram with attached PowerPoint connectors."""
import argparse
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("labels", nargs="+")
    args = parser.parse_args()
    if not 2 <= len(args.labels) <= 5 or any(not s.strip() for s in args.labels):
        parser.error("Provide 2 to 5 short labels")
    deck = Presentation()
    deck.slide_width = Inches(12)
    deck.slide_height = Inches(3)
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    count = len(args.labels)
    step = 11.6 / count
    nodes = []
    for index, label in enumerate(args.labels):
        node = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5 + step * index),
                                      Inches(0.88), Inches(step - 0.6), Inches(1.24))
        node.name = f"Stage {index + 1}"
        node.fill.solid()
        node.fill.fore_color.rgb = RGBColor.from_string("DDF2F1" if index else "E6EEFA")
        node.line.color.rgb = RGBColor.from_string("285571")
        node.text = label
        node.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        paragraph = node.text_frame.paragraphs[0]
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.font.size = Pt(17)
        paragraph.font.color.rgb = RGBColor.from_string("193B50")
        nodes.append(node)
    for left, right in zip(nodes, nodes[1:]):
        edge = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, 0, 0, 1, 1)
        edge.begin_connect(left, 3)
        edge.end_connect(right, 1)
        edge.line.color.rgb = RGBColor.from_string("285571")
        edge.line.width = Pt(2)
        arrow = OxmlElement("a:tailEnd")
        arrow.set("type", "triangle")
        edge._element.spPr.get_or_add_ln().append(arrow)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    deck.save(args.output)


if __name__ == "__main__":
    main()
