package local.animates.selfuse;

import org.json.JSONObject;
import java.net.URI;

public final class ClientConfig {
    public String base = "", model = "", key = "";
    public String protocol = "default", mode = "default", effort = "default";
    public String character = "Yuki";
    public String systemPrompt = "";
    // One explicitly approved frame, never persisted in profiles or chat history.
    public byte[] imageJpeg;
    public boolean memoryToolsEnabled;
    public volatile boolean memoryRequested;
    public String sharedContext="";
    public boolean stream = true;
    public int maxTokens = 256, contextTurns = 6, budgetBytes = 24000;
    public double temperature = 0.8;

    public static ClientConfig fromJson(JSONObject o) {
        ClientConfig c = new ClientConfig();
        c.base=o.optString("base", "").trim(); c.model=o.optString("model", "").trim();
        c.key=o.optString("key", ""); c.protocol=o.optString("protocol", "default");
        c.mode=o.optString("mode", "default"); c.effort=o.optString("effort", "default");
        c.character=o.optString("character", "Yuki"); c.stream=o.optBoolean("stream", true);
        c.systemPrompt=o.optString("systemPrompt", "");
        c.maxTokens=o.optInt("maxTokens",256);c.contextTurns=o.optInt("contextTurns",6);
        c.budgetBytes=o.optInt("budgetBytes",24000);c.temperature=o.optDouble("temperature",0.8);
        return c;
    }
    public JSONObject json(boolean includeKey) throws Exception {
        JSONObject o=new JSONObject();o.put("base",base);o.put("model",model);
        if(includeKey)o.put("key",key);
        o.put("protocol",protocol);o.put("mode",mode);o.put("effort",effort);
        o.put("character",character);o.put("stream",stream);o.put("maxTokens",maxTokens);
        o.put("systemPrompt",systemPrompt);
        o.put("contextTurns",contextTurns);o.put("budgetBytes",budgetBytes);o.put("temperature",temperature);
        return o;
    }
    public String profileId() {return base.replaceAll("/+$", "")+"\n"+model;}
    public String endpoint() throws Exception {
        URI u=new URI(base);
        if(u.getHost()==null||u.getUserInfo()!=null||u.getRawQuery()!=null||u.getFragment()!=null)
            throw new Exception("API 地址须为不含凭据或查询参数的完整地址");
        boolean local="127.0.0.1".equals(u.getHost())||"localhost".equals(u.getHost());
        if(!"https".equalsIgnoreCase(u.getScheme())&&!(local&&"http".equalsIgnoreCase(u.getScheme())))
            throw new Exception("远程 API 必须使用 HTTPS");
        if(model.isEmpty())throw new Exception("请先配置模型");
        if(maxTokens<1||maxTokens>8192||contextTurns<0||contextTurns>30||budgetBytes<1000||budgetBytes>200000)
            throw new Exception("输出或上下文预算超出允许范围");
        if(!("default".equals(protocol)||"deepseek".equals(protocol)||"openai".equals(protocol)))
            throw new Exception("未知思考参数协议");
        if(!("default".equals(mode)||"on".equals(mode)||"off".equals(mode)))throw new Exception("未知思考模式");
        if(!("default".equals(effort)||"minimal".equals(effort)||"low".equals(effort)||"medium".equals(effort)||"high".equals(effort)||"xhigh".equals(effort)))throw new Exception("未知思考强度");
        if(!Double.isFinite(temperature)||temperature<0||temperature>2)throw new Exception("温度须在 0–2 之间");
        String b=base.replaceAll("/+$", "");
        return b.endsWith("/chat/completions")?b:b+"/chat/completions";
    }
}
