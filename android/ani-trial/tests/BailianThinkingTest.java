import java.util.Collections;
import local.animates.selfuse.ApiClient;
import local.animates.selfuse.ClientConfig;
import org.json.JSONObject;

public final class BailianThinkingTest {
    private static JSONObject request(String base, String mode, String protocol) throws Exception {
        ClientConfig cfg = new ClientConfig();
        cfg.base = base;
        cfg.model = "deepseek-v4.1-flash";
        cfg.protocol = protocol;
        cfg.mode = mode;
        cfg.systemPrompt = "测试";
        return ApiClient.payload(cfg, Collections.emptyList(), "测试");
    }

    public static void main(String[] args) throws Exception {
        String official = "https://dashscope.aliyuncs.com/compatible-mode/v1";
        for (String suffix : new String[]{"", "/", "/chat/completions"}) {
            for (String mode : new String[]{"off", "on"}) {
                JSONObject body = request(official + suffix, mode, "deepseek");
                if (body.has("thinking") || body.getBoolean("enable_thinking") != mode.equals("on"))
                    throw new AssertionError("Official endpoint mode");
            }
        }
        JSONObject ordinary = request("https://example.invalid/v1", "off", "deepseek");
        if (ordinary.has("enable_thinking") || !ordinary.getJSONObject("thinking").getString("type").equals("disabled"))
            throw new AssertionError("Original DeepSeek protocol");
        JSONObject inherited = request(official, "default", "deepseek");
        if (inherited.has("enable_thinking") || inherited.has("thinking"))
            throw new AssertionError("Provider default");
        if (request(official, "off", "openai").has("enable_thinking"))
            throw new AssertionError("Explicit OpenAI protocol");
        System.out.println("9 payload checks passed");
    }
}
