import unittest

from blockmarkdown import markdown_to_blocks, block_to_block_type, BlockType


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


if __name__ == "__main__":
    unittest.main()
