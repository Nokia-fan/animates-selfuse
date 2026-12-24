"""Model-selected native effect metadata; never guess emotions from keywords."""
import json
from pathlib import Path
from voice_router import normalize_character

CATALOG=json.loads(Path(__file__).with_name('character_effects.json').read_text(encoding='utf-8'))['characters']


def allowed_effects(character):
    return list(CATALOG.get(normalize_character(character), []))


def expression_prompt(character):
    values=allowed_effects(character)
    if not values:return ''
    return ('\n宿主内部控制协议（不是朗读正文）：可在一句话前加 <emotion:ID>，'
            'ID只能从 neutral,'+','.join(values)+' 选择。根据你正在说的这句话的语义选择，'
            '不根据用户一句话中的关键词机械触发；普通交流用neutral，不强行夸张。'
            '情绪改变时才再加标记，最多3次。标记后仍为自然口语，不写动作旁白。'
            '这是唯一允许的内部情绪标记，宿主会剥离，用户看不到也听不到。')


class ExpressionStream:
    def __init__(self,character):
        self.allowed=set(allowed_effects(character))|{'neutral'}
        self.buffer=''
        self.count=0

    def feed(self,delta,final=False):
        self.buffer+=delta
        out=[]
        while self.buffer:
            start=self.buffer.find('<emotion:')
            if start<0:
                # Hold only a possible split marker, not normal text.
                keep=0
                if not final:
                    for n in range(1,min(9,len(self.buffer))+1):
                        if '<emotion:'.startswith(self.buffer[-n:]):keep=n
                text=self.buffer[:-keep] if keep else self.buffer
                if text:out.append(('text',text))
                self.buffer=self.buffer[-keep:] if keep else ''
                break
            if start:
                out.append(('text',self.buffer[:start]));self.buffer=self.buffer[start:]
            end=self.buffer.find('>')
            if end<0:
                if final or len(self.buffer)>96:self.buffer=''
                break
            token=self.buffer[9:end].strip().lower()
            self.buffer=self.buffer[end+1:]
            if token in self.allowed and self.count<3:
                out.append(('effect',token));self.count+=1
        return out
