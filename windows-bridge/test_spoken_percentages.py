import unittest

from conversation_text import plain_text, protected_boundary
from speech_buffer import SpeechBuffer


class PercentageTests(unittest.TestCase):
    def test_speech_only(self):
        for written, spoken in (
            ('从0%到100％，目前12.50%。', '从百分之0到百分之100，目前百分之12.50。'),
            ('+5%、-2.7％、−1%、＋３％、－１２．５%', '正百分之5、负百分之2.7、负百分之1、正百分之3、负百分之12.5'),
            ('10% 20% 30%', '百分之10 百分之20 百分之30'),
            ('3*5，10%+2%，10%-3%', '3乘5，百分之10+百分之2，百分之10-百分之3'),
        ):
            with self.subTest(written=written):
                self.assertEqual(plain_text(written), written)
                self.assertEqual(plain_text(written, speech=True), spoken)

    def test_non_percentages(self):
        for text in ('5%2', '5% 2', '5%-2', '5%a', '5%=2', '5 % 2', '5％２', 'v1.2%', '1.2.3%', '10%%'):
            with self.subTest(text=text):
                self.assertEqual(plain_text(text, speech=True), text)

    def test_markdown_links_and_actions(self):
        text = '**-12.5%**，[完成80％](https://example.org/50%25)（微笑20%）'
        self.assertEqual(plain_text(text), '-12.5%，完成80％')
        self.assertEqual(plain_text(text, speech=True), '负百分之12.5，完成百分之80')
        self.assertEqual(plain_text('https://example.org/25% HTTPS://example.org/30% 5%', speech=True), '百分之5')
        self.assertEqual(plain_text('```py\n20%\n```\n90%', speech=True), '百分之90')
        self.assertIsNone(protected_boundary('**尚未完成12%', 6))

    def test_all_interior_cuts(self):
        for token in ('0%', '100％', '+12.5%', '－０．０５％', '5%2', '5%2%3', '**10%**', '[10%](https://example.org/20%)',
                      'https://example.org/10%25'):
            text = f'读出{token} 完毕'
            for cut in range(3, 2 + len(token)):
                with self.subTest(token=token, cut=cut):
                    self.assertEqual(protected_boundary(text, cut), 2 + len(token))
            self.assertEqual(protected_boundary(text, 2), 2)

    def test_modulo_chains_and_adjacent_percentages(self):
        for token in ('5%2%3', '５％２％３', '5%2.5%3', '5%(2+3)', '5% x'):
            self.assertEqual(plain_text(token, speech=True), token)
        self.assertEqual(plain_text('增长5% 2天内', speech=True), '增长百分之5 2天内')
        self.assertEqual(plain_text('5%到10%，5%-10%，增长5%同比', speech=True),
                         '百分之5到百分之10，百分之5-百分之10，增长百分之5同比')

    def test_url_continues_in_later_chunks(self):
        for suffix in ('/10%', '/10%25', '/a%20b'):
            buffer = SpeechBuffer(8, 32, mode='legacy')
            prefix = '甲' * 70
            self.assertEqual(buffer.feed(prefix + 'https://example.org/path'), [])
            parts = buffer.feed(suffix + ' 完成30%。', final=True)
            self.assertEqual(''.join(plain_text(p, speech=True) for p in parts), prefix + ' 完成百分之30。')

    def test_url_prefix_and_bounded_wait(self):
        for n in range(1, 9):
            prefix = '甲' * (80 - n)
            buffer = SpeechBuffer(8, 32, mode='legacy')
            parts = []
            for char in prefix + 'https://example.org/a%20b，完成30%。':
                parts.extend(buffer.feed(char))
            parts.extend(buffer.feed('', final=True))
            self.assertEqual(''.join(plain_text(p, speech=True) for p in parts), prefix + '，完成百分之30。')
        url = 'https://example.org/'
        self.assertIsNone(protected_boundary(url, len(url)))
        self.assertEqual(protected_boundary(url, 4, final=True), len(url))
        self.assertEqual(protected_boundary(url.ljust(512, 'a'), 4), 512)

    def test_buffer_forced_cut(self):
        prefix = '甲' * 77
        buffer = SpeechBuffer(8, 32, mode='legacy')
        self.assertEqual(buffer.feed(prefix + '-12'), [])
        self.assertEqual(buffer.feed('.'), [])
        self.assertEqual(buffer.feed('5%随后'), [prefix + '-12.5%'])
        self.assertEqual(buffer.feed('', final=True), ['随后'])
