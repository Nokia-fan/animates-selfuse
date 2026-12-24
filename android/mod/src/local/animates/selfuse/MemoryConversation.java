package local.animates.selfuse;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.json.*;

/** Desktop memory_tool.py contract: one checked tool, one continuation, archive before enqueue. */
public final class MemoryConversation {
    private volatile boolean cancelled;private volatile HttpURLConnection connection;
    public void cancel(){cancelled=true;HttpURLConnection c=connection;if(c!=null)c.disconnect();}
    public static JSONObject tool()throws Exception{return new JSONObject().put("type","function").put("function",new JSONObject().put("name","request_memory_summary").put("description","用户明确表达值得长期保留的事实、偏好或约定时，主动请求后台整理本轮及尚未整理的对话，勿每轮调用。工具仅表示成功归档后排队，尚未生成；结果默认本机。").put("parameters",new JSONObject().put("type","object").put("properties",new JSONObject()).put("additionalProperties",false)));}
    private static final class Reply {String text="",reason="",thinking="";JSONObject raw;JSONArray calls=new JSONArray();boolean ended;}
    private static String read(InputStream in,int limit)throws Exception{if(in==null)return "";try(InputStream input=in;ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[8192];int n;while((n=input.read(b))!=-1){if(out.size()+n>limit)throw new Exception("模型响应过长");out.write(b,0,n);}return out.toString("UTF-8");}}
    private Reply request(ClientConfig cfg,JSONObject body,ApiClient.Listener listener)throws Exception{
        if(cancelled)throw new InterruptedIOException();HttpURLConnection c=(HttpURLConnection)new URL(cfg.endpoint()).openConnection();connection=c;c.setInstanceFollowRedirects(false);c.setConnectTimeout(15000);c.setReadTimeout(90000);c.setRequestMethod("POST");c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json; charset=utf-8");c.setRequestProperty("Accept",cfg.stream?"text/event-stream":"application/json");if(!cfg.key.isEmpty())c.setRequestProperty("Authorization","Bearer "+cfg.key);
        try{
            if(cancelled)throw new InterruptedIOException();byte[] bytes=body.toString().getBytes(StandardCharsets.UTF_8);c.setFixedLengthStreamingMode(bytes.length);try(OutputStream out=c.getOutputStream()){out.write(bytes);}if(cancelled)throw new InterruptedIOException();int code=c.getResponseCode();if(code<200||code>=300){read(c.getErrorStream(),65536);throw new Exception("自有API请求失败（HTTP "+code+"）；若服务不支持tools，可在记忆日记中关闭主动整理");}
            Reply r=new Reply();
            if(cfg.stream&&String.valueOf(c.getContentType()).contains("text/event-stream")){
                StringBuilder event=new StringBuilder(),text=new StringBuilder(),thinking=new StringBuilder(),id=new StringBuilder(),name=new StringBuilder(),arguments=new StringBuilder();boolean toolSeen=false;
                try(BufferedReader in=new BufferedReader(new InputStreamReader(c.getInputStream(),StandardCharsets.UTF_8))){String line;while(!cancelled&&(line=in.readLine())!=null){if(line.length()>1048576)throw new Exception("模型流式行过长");if(line.startsWith("data:")){if(event.length()>0)event.append('\n');event.append(line.substring(5).trim());}else if(line.isEmpty()&&event.length()>0){String value=event.toString();event.setLength(0);if(value.equals("[DONE]")){r.ended=true;break;}JSONObject packet=new JSONObject(value);if(packet.has("error"))throw new Exception("API返回错误");JSONArray choices=packet.optJSONArray("choices");if(choices==null||choices.length()==0)continue;JSONObject ch=choices.getJSONObject(0),delta=ch.optJSONObject("delta");if(delta!=null){Object content=delta.opt("content");if(content instanceof String){String part=(String)content;text.append(part);if(!part.isEmpty())listener.delta(part);}Object why=delta.opt("reasoning_content");if(why instanceof String)thinking.append((String)why);JSONArray calls=delta.optJSONArray("tool_calls");if(calls!=null)for(int i=0;i<calls.length();i++){JSONObject call=calls.getJSONObject(i);if(call.has("type")&&!call.optString("type").equals("function"))throw new Exception("不支持的工具类型");if(call.optInt("index",0)!=0)throw new Exception("仅支持一个记忆工具");toolSeen=true;String part=call.optString("id");if(!part.isEmpty()&&!id.toString().equals(part))id.append(part);JSONObject f=call.optJSONObject("function");if(f!=null){name.append(f.optString("name"));arguments.append(f.optString("arguments"));}if(id.length()+name.length()+arguments.length()>3000)throw new Exception("记忆工具参数过长");}}if(text.length()>200000||thinking.length()>200000)throw new Exception("模型响应过长");if(!ch.isNull("finish_reason")){r.reason=ch.optString("finish_reason");r.ended=true;}}}}
                r.text=text.toString();r.thinking=thinking.toString();if(toolSeen)r.calls.put(new JSONObject().put("id",id.toString()).put("type","function").put("function",new JSONObject().put("name",name.toString()).put("arguments",arguments.toString())));
                r.raw=new JSONObject().put("role","assistant").put("content",r.text.isEmpty()?JSONObject.NULL:r.text);if(!r.thinking.isEmpty())r.raw.put("reasoning_content",r.thinking);if(toolSeen)r.raw.put("tool_calls",r.calls);
            }else{
                JSONObject packet=new JSONObject(read(c.getInputStream(),1048576));if(packet.has("error"))throw new Exception("API返回错误");JSONArray choices=packet.optJSONArray("choices");if(choices==null||choices.length()==0)throw new Exception("API没有返回结果");JSONObject ch=choices.getJSONObject(0);r.raw=ch.getJSONObject("message");r.raw.put("role","assistant");r.text=r.raw.opt("content") instanceof String?r.raw.getString("content"):"";r.thinking=r.raw.optString("reasoning_content","");r.calls=r.raw.optJSONArray("tool_calls");if(r.calls==null)r.calls=new JSONArray();r.reason=ch.optString("finish_reason","");r.ended=true;if(!r.text.isEmpty())listener.delta(r.text);
            }
            if(cancelled)throw new InterruptedIOException();if(!r.ended)throw new Exception("流式连接提前结束，未归档或排队");return r;
        }finally{connection=null;c.disconnect();}
    }
    private static String checked(Reply r)throws Exception{
        if(r.calls.length()!=1||(!r.reason.equals("tool_calls")&&!r.reason.equals("stop")&&!r.reason.isEmpty()))throw new Exception("记忆工具调用不完整或数量无效");JSONObject call=r.calls.getJSONObject(0),f=call.getJSONObject("function");String id=call.optString("id");String arguments=f.optString("arguments","{}");if(id.isEmpty()||id.length()>256||!call.optString("type","function").equals("function")||!f.optString("name").equals("request_memory_summary")||arguments.length()>3000||!(arguments.trim().isEmpty()?"{}":arguments).replaceAll("\\s","").equals("{}"))throw new Exception("拒绝未知记忆工具或非空参数");return id;
    }
    private static int textBytes(JSONArray messages)throws Exception{int n=0;for(int i=0;i<messages.length();i++){JSONObject m=messages.getJSONObject(i);n+=m.optString("content","").getBytes(StandardCharsets.UTF_8).length;n+=m.optString("reasoning_content","").getBytes(StandardCharsets.UTF_8).length;JSONArray calls=m.optJSONArray("tool_calls");if(calls!=null)for(int j=0;j<calls.length();j++)n+=calls.getJSONObject(j).getJSONObject("function").toString().getBytes(StandardCharsets.UTF_8).length;}return n;}
    private static void budget(JSONArray messages,int maximum)throws Exception{while(textBytes(messages)>maximum&&messages.length()>4){messages.remove(1);messages.remove(1);}if(textBytes(messages)>maximum)throw new Exception("工具续答超过UTF-8文本预算，未压缩系统提示/当前问题或增加摘要调用");}
    private static boolean normal(String reason){return reason.isEmpty()||reason.equals("stop")||reason.equals("null");}
    public void execute(ClientConfig cfg,List<JSONObject> history,String question,ApiClient.Listener listener){
        cfg.memoryRequested=false;
        try{
            JSONObject body=ApiClient.payload(cfg,history,question);Reply first=request(cfg,body,listener);if(cancelled)return;
            if(first.calls.length()==0){if(first.text.trim().isEmpty())throw new Exception("API没有返回可显示的文字");if(!normal(first.reason)){listener.incomplete(first.text,"服务端结束原因："+first.reason);return;}listener.complete(first.text);return;}
            String id=checked(first);JSONArray messages=body.getJSONArray("messages");messages.put(first.raw);messages.put(new JSONObject().put("role","tool").put("tool_call_id",id).put("content",new JSONObject().put("accepted",true).put("status","pending_successful_turn_archive").put("note","仅在本轮完整回复成功归档后排队，记忆尚未生成；不要声称已经保存了记忆。").toString()));budget(messages,cfg.budgetBytes);body.put("tool_choice","none");
            Reply second=request(cfg,body,listener);if(cancelled)return;if(second.calls.length()!=0)throw new Exception("仅允许一次记忆工具续答，未排队");String text=first.text+second.text;if(text.trim().isEmpty())throw new Exception("工具续答没有可显示文字，未排队");if(!normal(second.reason)){listener.incomplete(text,"服务端结束原因："+second.reason);return;}cfg.memoryRequested=true;listener.complete(text);
        }catch(Exception e){if(!cancelled){String message=e.getMessage();if(message==null)message=e.getClass().getSimpleName();if(!cfg.key.isEmpty())message=message.replace(cfg.key,"[redacted]");listener.error(message);}}
    }
}
