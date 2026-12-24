"""One bounded Chat Completions tool round trip, never triggered by prose."""
import json
TOOL={'type':'function','function':{'name':'request_memory_summary','description':'用户表达值得长期保留的事实、偏好或约定时，主动请求后台整理本轮及尚未整理的对话。勿每轮调用。结果默认本机。','parameters':{'type':'object','properties':{},'additionalProperties':False}}}

def collect(cfg,parts):
    calls=cfg.setdefault('_memory_tool_calls',{})
    for part in parts or []:
        index=part.get('index',0)
        if index!=0:raise ValueError('仅支持一个记忆工具')
        item=calls.setdefault(index,{'id':'','type':'function','function':{'name':'','arguments':''}})
        if part.get('id'):item['id']+=part['id']
        for key in ('name','arguments'):item['function'][key]+=part.get('function',{}).get(key,'')
        if len(json.dumps(item))>3000:raise ValueError('工具参数过长')

def checked(cfg):
    calls=list(cfg.get('_memory_tool_calls',{}).values())
    for call in calls:
        if not call['id'] or call['function']['name']!='request_memory_summary' or json.loads(call['function']['arguments'] or '{}')!={}:raise ValueError('不支持的工具或参数')
    return calls
