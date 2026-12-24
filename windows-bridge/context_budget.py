"""Zero extra API calls: bound UTF-8 input text, retaining whole recent turns."""
class ContextBudgetError(ValueError):
    pass


def text_bytes(messages):
    total=0
    for message in messages:
        content=message.get('content','')
        if isinstance(content,str):total+=len(content.encode('utf-8'))
        elif isinstance(content,list):
            total+=sum(len(p.get('text','').encode('utf-8')) for p in content if p.get('type')=='text')
    return total


def fit_messages(cfg,messages):
    result=list(messages)
    limit=cfg.get('context_budget_bytes',24000)
    first=0
    while first<len(result) and result[first].get('role') in ('system','developer'):first+=1
    dropped=0
    while text_bytes(result)>limit and len(result)>first+1:
        end=first+1
        while end<len(result)-1 and result[end].get('role')!='user':end+=1
        dropped+=end-first
        del result[first:end]
    size=text_bytes(result)
    if size>limit:raise ContextBudgetError('系统提示词和本次输入超过文本预算，请缩短内容或提高输入预算；尚未调用模型。')
    return result,{'input_text_bytes':size,'context_budget_bytes':limit,'history_dropped_messages':dropped}
