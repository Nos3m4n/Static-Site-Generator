import unittest

from textnode import TextNode, TextType
from inlinemarkdown import split_nodes_delimiter, extract_markdown_images, extract_markdown_links, split_nodes_image, split_nodes_link, text_to_textnodes


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_bold(self):
        node = TextNode("This is text with a **bolded phrase** in the middle", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded phrase", TextType.BOLD),
                TextNode(" in the middle", TextType.TEXT),
            ],
        )

    def test_italic(self):
        node = TextNode("An _italic_ word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("An ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_multiple_sections(self):
        node = TextNode("One **bold** and another **bold** here", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("One ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" and another ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" here", TextType.TEXT),
            ],
        )

    def test_delimiter_at_start(self):
        node = TextNode("**Bold** at the start", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("Bold", TextType.BOLD),
                TextNode(" at the start", TextType.TEXT),
            ],
        )

    def test_delimiter_at_end(self):
        node = TextNode("Ends with `code`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("Ends with ", TextType.TEXT),
                TextNode("code", TextType.CODE),
            ],
        )

    def test_whole_text_delimited(self):
        node = TextNode("_all italic_", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertListEqual(new_nodes, [TextNode("all italic", TextType.ITALIC)])

    def test_no_delimiter(self):
        node = TextNode("Just plain text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(new_nodes, [TextNode("Just plain text", TextType.TEXT)])

    def test_non_text_node_unchanged(self):
        node = TextNode("already **bold**", TextType.BOLD)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(new_nodes, [node])

    def test_multiple_input_nodes(self):
        nodes = [
            TextNode("First `code`", TextType.TEXT),
            TextNode("bold already", TextType.BOLD),
            TextNode("`more` code", TextType.TEXT),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("First ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode("bold already", TextType.BOLD),
                TextNode("more", TextType.CODE),
                TextNode(" code", TextType.TEXT),
            ],
        )

    def test_chained_bold_then_italic(self):
        node = TextNode("**bold** and _italic_", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        new_nodes = split_nodes_delimiter(new_nodes, "_", TextType.ITALIC)
        self.assertListEqual(
            new_nodes,
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
        )

    def test_unclosed_delimiter_raises(self):
        node = TextNode("This is `unclosed code", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "`", TextType.CODE)

    def test_unclosed_bold_raises(self):
        node = TextNode("**one** and **two", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "**", TextType.BOLD)

class TestExtractMarkdownImages(unittest.TestCase):
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_multiple_images(self):
        text = (
            "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) "
            "and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        )
        self.assertListEqual(
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
            extract_markdown_images(text),
        )

    def test_no_images(self):
        self.assertListEqual([], extract_markdown_images("Just plain text"))

    def test_empty_alt_text(self):
        self.assertListEqual(
            [("", "https://example.com/pic.png")],
            extract_markdown_images("![](https://example.com/pic.png)"),
        )

    def test_images_ignore_links(self):
        text = "A [link](https://www.boot.dev) and an ![image](https://i.imgur.com/zjjcJKZ.png)"
        self.assertListEqual(
            [("image", "https://i.imgur.com/zjjcJKZ.png")],
            extract_markdown_images(text),
        )

class TestExtractMarkdownLinks(unittest.TestCase):
    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with a link [to boot dev](https://www.boot.dev)"
        )
        self.assertListEqual([("to boot dev", "https://www.boot.dev")], matches)

    def test_multiple_links(self):
        text = (
            "This is text with a link [to boot dev](https://www.boot.dev) "
            "and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        self.assertListEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            extract_markdown_links(text),
        )

    def test_no_links(self):
        self.assertListEqual([], extract_markdown_links("Just plain text"))

    def test_links_ignore_images(self):
        text = "An ![image](https://i.imgur.com/zjjcJKZ.png) and a [link](https://www.boot.dev)"
        self.assertListEqual(
            [("link", "https://www.boot.dev")],
            extract_markdown_links(text),
        )

    def test_link_at_start(self):
        self.assertListEqual(
            [("start", "https://example.com")],
            extract_markdown_links("[start](https://example.com) of the line"),
        )

class TestSplitNodesImage(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_single_image_only(self):
        node = TextNode("![image](https://www.example.com/image.png)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("image", TextType.IMAGE, "https://www.example.com/image.png")],
            split_nodes_image([node]),
        )

    def test_image_with_trailing_text(self):
        node = TextNode("![pic](https://example.com/a.png) after the image", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("pic", TextType.IMAGE, "https://example.com/a.png"),
                TextNode(" after the image", TextType.TEXT),
            ],
            split_nodes_image([node]),
        )

    def test_adjacent_images(self):
        node = TextNode(
            "![a](https://example.com/a.png)![b](https://example.com/b.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("a", TextType.IMAGE, "https://example.com/a.png"),
                TextNode("b", TextType.IMAGE, "https://example.com/b.png"),
            ],
            split_nodes_image([node]),
        )

    def test_no_images(self):
        node = TextNode("Just plain text", TextType.TEXT)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_images_leave_links_alone(self):
        node = TextNode(
            "A [link](https://www.boot.dev) and an ![image](https://example.com/i.png)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("A [link](https://www.boot.dev) and an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://example.com/i.png"),
            ],
            split_nodes_image([node]),
        )

    def test_non_text_node_unchanged(self):
        node = TextNode("![image](https://example.com/i.png)", TextType.BOLD)
        self.assertListEqual([node], split_nodes_image([node]))

    def test_multiple_input_nodes(self):
        nodes = [
            TextNode("First ![one](https://example.com/1.png)", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode("![two](https://example.com/2.png) last", TextType.TEXT),
        ]
        self.assertListEqual(
            [
                TextNode("First ", TextType.TEXT),
                TextNode("one", TextType.IMAGE, "https://example.com/1.png"),
                TextNode("bold", TextType.BOLD),
                TextNode("two", TextType.IMAGE, "https://example.com/2.png"),
                TextNode(" last", TextType.TEXT),
            ],
            split_nodes_image(nodes),
        )

class TestSplitNodesLink(unittest.TestCase):
    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
            ],
            split_nodes_link([node]),
        )

    def test_link_with_trailing_text(self):
        node = TextNode("[home](https://example.com) is here", TextType.TEXT)
        self.assertListEqual(
            [
                TextNode("home", TextType.LINK, "https://example.com"),
                TextNode(" is here", TextType.TEXT),
            ],
            split_nodes_link([node]),
        )

    def test_single_link_only(self):
        node = TextNode("[boot dev](https://www.boot.dev)", TextType.TEXT)
        self.assertListEqual(
            [TextNode("boot dev", TextType.LINK, "https://www.boot.dev")],
            split_nodes_link([node]),
        )

    def test_no_links(self):
        node = TextNode("Just plain text", TextType.TEXT)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_links_leave_images_alone(self):
        node = TextNode(
            "An ![image](https://example.com/i.png) and a [link](https://www.boot.dev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            [
                TextNode("An ![image](https://example.com/i.png) and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://www.boot.dev"),
            ],
            split_nodes_link([node]),
        )

    def test_non_text_node_unchanged(self):
        node = TextNode("[link](https://www.boot.dev)", TextType.ITALIC)
        self.assertListEqual([node], split_nodes_link([node]))

    def test_images_then_links(self):
        node = TextNode(
            "See ![cat](https://example.com/cat.png) or visit [boot dev](https://www.boot.dev).",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link(split_nodes_image([node]))
        self.assertListEqual(
            [
                TextNode("See ", TextType.TEXT),
                TextNode("cat", TextType.IMAGE, "https://example.com/cat.png"),
                TextNode(" or visit ", TextType.TEXT),
                TextNode("boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(".", TextType.TEXT),
            ],
            new_nodes,
        )

class TestTextToTextNodes(unittest.TestCase):
    def test_everything(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` and an "
            "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        )
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            text_to_textnodes(text),
        )

    def test_plain_text(self):
        self.assertListEqual(
            [TextNode("Just plain text", TextType.TEXT)],
            text_to_textnodes("Just plain text"),
        )

    def test_only_bold(self):
        self.assertListEqual(
            [TextNode("bold", TextType.BOLD)],
            text_to_textnodes("**bold**"),
        )

    def test_bold_and_italic(self):
        self.assertListEqual(
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" then ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
            text_to_textnodes("**bold** then _italic_"),
        )

    def test_multiple_links_and_images(self):
        text = (
            "![a](https://example.com/a.png) [one](https://one.com) "
            "and [two](https://two.com)"
        )
        self.assertListEqual(
            [
                TextNode("a", TextType.IMAGE, "https://example.com/a.png"),
                TextNode(" ", TextType.TEXT),
                TextNode("one", TextType.LINK, "https://one.com"),
                TextNode(" and ", TextType.TEXT),
                TextNode("two", TextType.LINK, "https://two.com"),
            ],
            text_to_textnodes(text),
        )

    def test_code(self):
        self.assertListEqual(
            [
                TextNode("Use ", TextType.TEXT),
                TextNode("print()", TextType.CODE),
                TextNode(" here", TextType.TEXT),
            ],
            text_to_textnodes("Use `print()` here"),
        )

    def test_unclosed_delimiter_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("This **never closes")


if __name__ == "__main__":
    unittest.main()
