import unittest

from blockmarkdown import (
    markdown_to_blocks,
    block_to_block_type,
    BlockType,
    markdown_to_html_node,
)


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_heading_paragraph_list(self):
        md = """# This is a heading

This is a paragraph of text. It has some **bold** and _italic_ words inside of it.

- This is the first list item in a list block
- This is a list item
- This is another list item"""
        self.assertEqual(
            markdown_to_blocks(md),
            [
                "# This is a heading",
                "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.",
                "- This is the first list item in a list block\n- This is a list item\n- This is another list item",
            ],
        )

    def test_excessive_newlines(self):
        md = """
First block



Second block





Third block
"""
        self.assertEqual(
            markdown_to_blocks(md),
            ["First block", "Second block", "Third block"],
        )

    def test_strips_whitespace(self):
        md = "   leading spaces\n\ntrailing spaces   \n\n\tand a tab\t"
        self.assertEqual(
            markdown_to_blocks(md),
            ["leading spaces", "trailing spaces", "and a tab"],
        )

    def test_single_block(self):
        self.assertEqual(markdown_to_blocks("Just one block"), ["Just one block"])

    def test_empty_string(self):
        self.assertEqual(markdown_to_blocks(""), [])

    def test_only_whitespace(self):
        self.assertEqual(markdown_to_blocks("\n\n   \n\n\n"), [])


class TestBlockToBlockType(unittest.TestCase):
    def test_headings(self):
        for i in range(1, 7):
            self.assertEqual(block_to_block_type("#" * i + " Heading"), BlockType.HEADING)

    def test_seven_hashes_is_paragraph(self):
        self.assertEqual(block_to_block_type("####### Too many"), BlockType.PARAGRAPH)

    def test_heading_needs_space(self):
        self.assertEqual(block_to_block_type("#NoSpace"), BlockType.PARAGRAPH)

    def test_code(self):
        self.assertEqual(block_to_block_type("```\ncode here\n```"), BlockType.CODE)

    def test_code_multiple_lines(self):
        block = "```\ndef f():\n    return 1\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_unclosed_code_is_paragraph(self):
        self.assertEqual(block_to_block_type("```\ncode here"), BlockType.PARAGRAPH)

    def test_quote(self):
        self.assertEqual(block_to_block_type("> line one\n> line two"), BlockType.QUOTE)

    def test_quote_without_space(self):
        self.assertEqual(block_to_block_type(">no space\n>still a quote"), BlockType.QUOTE)

    def test_quote_with_unquoted_line_is_paragraph(self):
        self.assertEqual(block_to_block_type("> quoted\nnot quoted"), BlockType.PARAGRAPH)

    def test_unordered_list(self):
        self.assertEqual(block_to_block_type("- one\n- two\n- three"), BlockType.UNORDERED_LIST)

    def test_unordered_list_needs_space(self):
        self.assertEqual(block_to_block_type("-one\n-two"), BlockType.PARAGRAPH)

    def test_unordered_list_mixed_lines_is_paragraph(self):
        self.assertEqual(block_to_block_type("- one\ntwo"), BlockType.PARAGRAPH)

    def test_ordered_list(self):
        self.assertEqual(block_to_block_type("1. one\n2. two\n3. three"), BlockType.ORDERED_LIST)

    def test_ordered_list_double_digits(self):
        block = "\n".join(f"{i}. item" for i in range(1, 12))
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_ordered_list_must_start_at_one(self):
        self.assertEqual(block_to_block_type("2. two\n3. three"), BlockType.PARAGRAPH)

    def test_ordered_list_must_increment(self):
        self.assertEqual(block_to_block_type("1. one\n3. three"), BlockType.PARAGRAPH)

    def test_ordered_list_needs_space(self):
        self.assertEqual(block_to_block_type("1.one\n2.two"), BlockType.PARAGRAPH)

    def test_paragraph(self):
        self.assertEqual(block_to_block_type("Just a normal paragraph\nover two lines"), BlockType.PARAGRAPH)


class TestMarkdownToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_headings(self):
        md = """
# Heading 1

### Heading with **bold**

###### Heading 6
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><h1>Heading 1</h1><h3>Heading with <b>bold</b></h3><h6>Heading 6</h6></div>",
        )

    def test_quote(self):
        md = """
> This is a quote
> with _italic_ in it
>and no space here
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><blockquote>This is a quote with <i>italic</i> in it and no space here</blockquote></div>",
        )

    def test_unordered_list(self):
        md = """
- first item
- second with `code`
- third
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ul><li>first item</li><li>second with <code>code</code></li><li>third</li></ul></div>",
        )

    def test_ordered_list(self):
        md = """
1. first
2. second with **bold**
3. third
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ol><li>first</li><li>second with <b>bold</b></li><li>third</li></ol></div>",
        )

    def test_link_in_paragraph(self):
        md = "Visit [boot dev](https://www.boot.dev) today"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            '<div><p>Visit <a href="https://www.boot.dev">boot dev</a> today</p></div>',
        )

    def test_mixed_document(self):
        md = """
# Title

Some intro text.

- a
- b

1. one
2. two

> a wise quote

```
code here
```
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><h1>Title</h1><p>Some intro text.</p>"
            "<ul><li>a</li><li>b</li></ul>"
            "<ol><li>one</li><li>two</li></ol>"
            "<blockquote>a wise quote</blockquote>"
            "<pre><code>code here\n</code></pre></div>",
        )


if __name__ == "__main__":
    unittest.main()
