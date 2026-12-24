"""CPU dictionary boundaries with a retained right-context window; no LLM."""
import logging
from pathlib import Path
import re
import threading

_tokenizer=None
_lock=threading.Lock()


def warmup():
    global _tokenizer
    if _tokenizer is None:
        with _lock:
            if _tokenizer is None:
                import jieba
                jieba.setLogLevel(logging.WARNING)
                tokenizer=jieba.Tokenizer()
                cache=Path(__file__).resolve().parent/'download_tmp';cache.mkdir(exist_ok=True)
                tokenizer.tmp_dir=str(cache);tokenizer.cache_file='animates-jieba-0.42.1.cache'
                tokenizer.initialize();_tokenizer=tokenizer
    return _tokenizer


def safe_boundary(text,limit,lookahead=6,minimum=12):
    """Keep the uncertain suffix; dictionary boundaries are not semantic proof."""
    maximum=min(limit,len(text)-lookahead)
    if maximum<minimum:return None
    candidates=[end for word,start,end in warmup().tokenize(text,HMM=False) if minimum<=end<=maximum
                and text[end-1] not in '的地得把被和与及向跟于为在对将也就很更最都再不没会能想要让这那']
    spans=[m.span() for m in re.finditer(r'[A-Za-z0-9_]+(?:[./%+\-][A-Za-z0-9_]+)*',text)]
    for end in reversed(candidates):
        if any(a<end<b for a,b in spans):continue
        if text[end:end+2] in ('毫秒','分钟','小时','公里') or text[end:end+1] in ('元','度','%'):continue
        return end
    return None
