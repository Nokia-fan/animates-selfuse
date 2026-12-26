import unittest

from conversation_text import plain_text, protected_boundary
from speech_buffer import SpeechBuffer


class MultiplicationTests(unittest.TestCase):
    def test_spoken_and_displayed_products_keep_the_operator(self):
        for expr in ('3*5', '3 * 5', '3\t*\t5'):
            with self.subTest(expr=expr):
                self.assertEqual(plain_text(expr, speech=True), '3乘5')
                self.assertEqual(plain_text(expr), '3*5')
        self.assertEqual(plain_text('2.5 * 3 * 4', speech=True), '2.5乘3乘4')

    def test_product_does_not_wait_for_a_markdown_closing_star(self):
        for expr in ('3*5', '3 * 5'):
            with self.subTest(expr=expr):
                buffer = SpeechBuffer(8, 32)
                sentence = f'这道题的答案是 {expr}。'
                self.assertEqual(buffer.feed(sentence), [sentence])
                self.assertEqual(buffer.feed('', final=True), [])

    def test_buffer_does_not_split_a_product_at_the_operator(self):
        text = '计算 2.5 * 30 * 4，继续。'
        for cut in (text.index('*'), text.index('*') + 1, text.rindex('*') + 2):
            self.assertEqual(protected_boundary(text, cut), text.index('，'))

    def test_markdown_and_actions_stay_protected(self):
        self.assertIsNone(protected_boundary('请看 **未完成', 8))
        self.assertEqual(plain_text('**注意**，*轻轻挥手*3 * 5。', speech=True), '注意，3乘5。')
        self.assertEqual(plain_text('**3** 和 **5**', speech=True), '3 和 5')
