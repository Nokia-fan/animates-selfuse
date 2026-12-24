package local.animates.selfuse;

import org.json.JSONObject;

public final class ImportedChatLimitTest {
    public static void main(String[] args)throws Exception{
        JSONObject o=new JSONObject().put("model","deepseek-v4.1-flash");
        if(ClientConfig.fromJson(o).maxTokens!=1024)throw new AssertionError("missing cap");
        if(ClientConfig.fromJson(o.put("maxTokens",256)).maxTokens!=256)throw new AssertionError("stored cap");
        o.remove("maxTokens");
        if(ClientConfig.fromJson(o.put("model","other")).maxTokens!=256)throw new AssertionError("other model");
        System.out.println("3 imported cap cases passed");
    }
}
