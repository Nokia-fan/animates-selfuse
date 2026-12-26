"""Plain conversation output; no extra model call or invented emotion labels."""
import html
import re

VOICE_STYLE = ('当前界面用于实时语音对话。请用自然口语和简短纯文本回答，通常先用一两句话回应；'
               '用户要求详细说明时再展开。聊天时像熟人语音一样鲜活灵动，可按语境自然带入少量口语语气词与轻笑'
               '（如“嘿”“呀”“啦”“呢”“哎呀”“哈哈”等），让语调更有起伏，但不过度堆砌。'
               '不要用 Markdown 标题、加粗、表格、项目符号、代码围栏，'
               '不要写星号或括号包围的动作、表情、心理旁白。情绪通过措辞自然表达，不输出情绪标签。'
               '用户明确要求代码或格式化内容时可以提供，但不要把格式标记当作要朗读的话。')


_URL = re.compile(r'https?://[^\s，。！？；、]+', re.I)
_URL_PREFIXES = {scheme[:n] for scheme in ('http://', 'https://') for n in range(1, len(scheme) + 1)}
_SIGN = {'+': '正', '＋': '正', '-': '负', '－': '负', '−': '负'}
_NUMBER = r'[0-9０-９]+(?:[.．][0-9０-９]+)?'
_PERCENT = re.compile(
    rf'(?<![a-zA-Z0-9０-９_.．%％])(?P<sign>[+＋－−-]?)(?P<number>{_NUMBER})[%％]'
    rf'(?P<modulo>{_NUMBER}(?:[%％]{_NUMBER})*[%％]?'
    rf'|[ \t]*[+＋－−-]?{_NUMBER}(?![0-9０-９%％\u4e00-\u9fff]|[.．][0-9０-９])'
    r'|[ \t]*(?:[a-zA-Z_][a-zA-Z_0-9]*|\([0-9a-zA-Z+*/. \t-]+\))|[%％=])?'
)
_OPEN_NUMBER = re.compile(r'(?<![0-9０-９])(?:[+＋－−-]?[0-9０-９]+(?:[.．][0-9０-９]*)?|[+＋－−-])\Z')
_DIGITS = str.maketrans('０１２３４５６７８９．', '0123456789.')


def _spoken_percent(match):
    if match['modulo']:
        return match[0]
    return _SIGN.get(match['sign'], '') + '百分之' + match['number'].translate(_DIGITS)


def protected_boundary(text, boundary, final=False):
    """Do not cut links or paired Markdown/action spans across TTS requests."""
    for match in re.finditer(r'\*{1,2}[^*\n]*\*{1,2}|!?\[[^\]\n]*\]\([^\)\n]*\)|[（(][^（）()\n]*[）)]|```[\s\S]*?```', text):
        if match.start()<boundary<match.end():boundary=match.end()
    # A split inside a bare URL would expose its encoded suffix to speech cleanup.
    wait = not final and len(text) < 512
    if wait:
        tail = text[-len('https://'):].lower()
        if any(tail.endswith(prefix) and len(text) - len(prefix) < boundary for prefix in _URL_PREFIXES):
            return None
    for url in _URL.finditer(text):
        if url.start() < boundary <= url.end() and text[max(0, url.start()-2):url.start()] != '](':
            if wait and url.end() == len(text):
                return None
            boundary = url.end()
    # Keep modulo together too, so a cut cannot turn 5%2 into a standalone 5%.
    for match in _PERCENT.finditer(text):
        if match.start() < boundary < match.end():
            boundary = match.end()
    prefix=text[:boundary]
    # Wait for incomplete markup, but keep malformed output bounded.
    if wait:
        # A hard length cut can land before the next chunk supplies the percent sign.
        number = _OPEN_NUMBER.search(text)
        if number and number.start() < boundary:
            return None
        for match in re.finditer(r'!?\[[^\]\n]*\]\(',text):
            if match.start()<boundary and ')' not in text[match.end():]:return None
        stars=re.findall(r'\*{1,2}',prefix)
        if len(stars)%2 or prefix.count('[')>prefix.count(']') or prefix.count('](')>prefix.count(')') or prefix.count('```')%2:
            return None
    return boundary


def plain_text(text, *, speech=False):
    """Keep ordinary parenthetical facts and emphasized words; drop stage directions."""
    text = re.sub(r'```[^\n]*\n?[\s\S]*?(?:```|$)', '' if speech else lambda m: m[0].replace('```', ''), text)
    text = re.sub(r'!?\[([^\]\n]*)\]\([^\)\n]*\)', r'\1', text)
    # Only recognizable stage-direction prefixes: never remove every parenthesis.
    action = r'(?:轻轻|微微|缓缓|笑着|微笑|点头|摇头|挥手|眨眼|叹气|脸红|害羞地|开心地|歪头|摸摸|抱住|看着你|思考中)'
    text = re.sub(r'[（(]\s*'+action+r'[^（）()\n]{0,55}[）)]', '', text)
    text = re.sub(r'\*{1,2}\s*'+action+r'[^*\n]{0,55}\*{1,2}', '', text)
    text = re.sub(r'(?m)^\s{0,3}(?:#{1,6}\s+|>\s*|[-+*]\s+|\d+[.)、]\s+)', '', text)
    if speech:text=re.sub(r'(?<=\d)\*(?=\d)','乘',text)
    text = re.sub(r'(?<!\d)\*+|\*+(?!\d)|`+|~~', '', text)
    text = re.sub(r'(?<!\w)_{1,2}|_{1,2}(?!\w)', '', text)
    if speech:
        text = _URL.sub('', text)
        text = _PERCENT.sub(_spoken_percent, text)
        text = re.sub(r'[\U0001f000-\U0001faff\u2600-\u27bf\ufe0f\u200d]', '', text)
    text = html.unescape(text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()
